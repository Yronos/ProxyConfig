"""共享下载、内存去重和磁盘缓存；HTTP 错误不能伪装成空规则集。"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    if path.exists() and path.read_bytes() == data:
        return
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
        os.replace(temporary, path)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def safe_path(root, relative):
    relative = Path(relative)
    root = Path(root).resolve()
    path = (root / relative).resolve()
    if relative.is_absolute() or not path.is_relative_to(root) or path == root:
        raise ValueError(f"路径必须位于指定目录内: {relative}")
    return path


class Sources:
    def __init__(self, root, cache, options=None, offline=False):
        self.root, self.cache = Path(root), Path(cache)
        self.options = options or {}
        self.offline = offline
        self.texts = {}

    def fetch(self, location):
        if not location.startswith(("https://", "http://")):
            return safe_path(self.root, location).read_text(encoding="utf-8-sig")
        path = self.cache / (hashlib.sha256(location.encode()).hexdigest() + ".txt")
        metadata_path = path.with_suffix(".json")
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if not isinstance(metadata, dict):
                metadata = {}
        except (OSError, ValueError):
            metadata = {}
        cached = path.read_bytes() if path.is_file() else None
        if cached is not None and metadata.get("sha256") not in (None, hashlib.sha256(cached).hexdigest()):
            cached, metadata = None, {}
        ttl = self.options.get("cache_ttl_seconds", 21600)
        checked = metadata.get("checked_at", path.stat().st_mtime if path.is_file() else 0)
        if not isinstance(checked, (int, float)):
            checked = 0
        if cached is not None and (self.offline or (ttl > 0 and time.time() - checked < ttl)):
            return cached.decode("utf-8")
        if self.offline:
            raise RuntimeError(f"离线缓存缺失: {location}")
        attempts = self.options.get("retries", 3)
        limit = self.options.get("max_bytes", 128 * 1024 * 1024)
        for attempt in range(attempts):
            try:
                headers = {"User-Agent": "ProxyConfig-rulekit/2", "Accept-Encoding": "identity"}
                if cached is not None and self.options.get("conditional_requests", True):
                    for field, header in (("etag", "If-None-Match"), ("last_modified", "If-Modified-Since")):
                        if metadata.get(field):
                            headers[header] = metadata[field]
                request = Request(location, headers=headers)
                with urlopen(request, timeout=self.options.get("timeout", 30)) as response:
                    payload = response.read(limit + 1)
                    if len(payload) > limit:
                        raise ValueError(f"响应超过 {limit} 字节: {location}")
                    if "html" in response.headers.get("Content-Type", "").lower():
                        raise ValueError(f"规则源返回 HTML: {location}")
                    validators = {"etag": response.headers.get("ETag"), "last_modified": response.headers.get("Last-Modified")}
                text = payload.decode("utf-8-sig")
                if not text.strip() or text.lstrip().lower().startswith(("<!doctype html", "<html")):
                    raise ValueError(f"规则源为空或为 HTML: {location}")
                atomic_write(path, text)
                atomic_write(metadata_path, json.dumps({**validators, "checked_at": time.time(),
                                                       "sha256": hashlib.sha256(text.encode()).hexdigest()}))
                return text
            except (HTTPError, URLError, TimeoutError, OSError) as error:
                if isinstance(error, HTTPError) and error.code == 304 and cached is not None:
                    atomic_write(metadata_path, json.dumps({**metadata, "checked_at": time.time()}))
                    error.close()
                    return cached.decode("utf-8")
                if isinstance(error, HTTPError) and error.code not in {408, 429} and error.code < 500:
                    raise
                if attempt + 1 == attempts:
                    raise RuntimeError(f"下载失败: {location}: {error}") from error
                time.sleep(min(2 ** attempt, 8))
        raise ValueError("retries 必须至少为 1")

    def prefetch(self, locations, workers=6):
        pending = sorted(set(locations) - self.texts.keys())
        with ThreadPoolExecutor(max_workers=workers) as pool:
            # map 保持输入顺序；工作线程只返回结果，缓存字典由主线程写入。
            for location, content in zip(pending, pool.map(self.fetch, pending)):
                self.texts[location] = content

    def read(self, location):
        if location not in self.texts:
            self.texts[location] = self.fetch(location)
        return self.texts[location]

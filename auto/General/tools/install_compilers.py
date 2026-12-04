#!/usr/bin/env python3
"""每轮解析 GitHub 最新正式版，再按同一份解析清单下载；缓存不能固定旧版本。"""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import sys
import tarfile
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rulekit.schema import fields
from rulekit.config_io import read_config


def fetch(url, *, api=False):
    headers = {"User-Agent": "ProxyConfig-rulekit/2", "Accept": "application/vnd.github+json" if api else "application/octet-stream"}
    # Token 只发往 GitHub API；不转发给下载服务器或日志。
    if api and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    limit = 16 * 1024 * 1024 if api else 256 * 1024 * 1024
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=120) as response:
                data = response.read(limit + 1)
            if len(data) > limit:
                raise ValueError(f"下载文件超出大小限制: {url}")
            return data
        except (HTTPError, URLError, OSError) as error:
            if isinstance(error, HTTPError) and error.code not in {408, 429} and error.code < 500:
                raise RuntimeError(f"GitHub 请求失败 HTTP {error.code}: {url}") from error
            if attempt == 2:
                raise RuntimeError(f"下载失败: {url}: {error}") from error
            time.sleep(2 ** attempt)


def asset_name(name, version, system):
    if name == "mihomo":
        return f"mihomo-{system}-amd64-{version}" + (".zip" if system == "windows" else ".gz")
    if name == "sing-box":
        return f"sing-box-{version[1:]}-{system}-amd64" + (".zip" if system == "windows" else ".tar.gz")
    raise ValueError(f"未知编译器: {name}")


def resolve(config, system=None, machine=None):
    system = system or platform.system().lower()
    machine = machine or platform.machine().lower()
    if system not in {"linux", "windows"} or machine not in {"amd64", "x86_64"}:
        raise ValueError(f"安装器支持 Linux/Windows amd64，当前为 {system}/{machine}")
    compilers = {}
    if not isinstance(config, dict) or set(config) - {'mihomo', 'sing-box', 'description'}:
        raise ValueError('编译器配置只允许 mihomo、sing-box 和 description')
    for name, entry in config.items():
        if name == 'description':
            continue
        if entry.get("channel") != "latest-stable" or "version" in entry:
            raise ValueError(f"{name}: 使用 channel=latest-stable，不填写固定 version")
        fields(entry, 'compiler', name)
        repository = entry["repository"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise ValueError(f"无效 repository: {repository}")
        release = json.loads(fetch(f"https://api.github.com/repos/{repository}/releases/latest", api=True))
        version = release.get("tag_name", "")
        # latest API 已排除预发布；额外检查元数据与标签，禁止误用 alpha/beta/rc。
        if release.get("draft") is not False or release.get("prerelease") is not False or not re.fullmatch(r"v\d+\.\d+\.\d+", version):
            raise ValueError(f"{name}: latest 未返回有效正式版本: {version}")
        filename = asset_name(name, version, system)
        assets = [a for a in release.get("assets", []) if a.get("name") == filename]
        if len(assets) != 1:
            raise ValueError(f"{name} {version}: 未找到唯一的 {filename}，请检查上游布局")
        asset = assets[0]
        expected_url = f"https://github.com/{repository}/releases/download/{version}/{filename}"
        if asset.get("browser_download_url") != expected_url:
            raise ValueError(f"{name}: 发布附件 URL 与预期不符")
        digest = asset.get("digest")
        if digest is not None and not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError(f"{name}: 不支持的附件摘要 {digest}")
        compilers[name] = {"repository": repository, "version": version, "asset": filename,
                           "url": expected_url, "digest": digest}
    key = hashlib.sha256(json.dumps({"platform":system, "compilers":compilers}, sort_keys=True).encode()).hexdigest()
    return {"schema":1, "platform":system, "architecture":"amd64", "compilers":compilers,
            "cache_key":key, "resolved_at":datetime.now(timezone.utc).isoformat()}


def unpack(name, filename, payload, system):
    executable_name = name + (".exe" if system == "windows" else "")
    if filename.endswith(".gz") and name == "mihomo":
        return gzip.decompress(payload)
    if filename.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(payload)) as package:
            matches = [n for n in package.namelist() if Path(n).name == executable_name
                       or (name == "mihomo" and Path(n).name.startswith("mihomo-") and n.endswith(".exe"))]
            if len(matches) != 1:
                raise ValueError(f"无法唯一识别可执行文件: {filename}: {matches}")
            return package.read(matches[0])
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as package:
        matches = [m for m in package.getmembers() if m.isfile() and Path(m.name).name == executable_name]
        if len(matches) != 1:
            raise ValueError(f"无法唯一识别可执行文件: {filename}")
        return package.extractfile(matches[0]).read()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def install(plan, destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    if plan.get("schema") != 1 or plan.get("platform") != platform.system().lower():
        raise ValueError("版本清单格式或平台与当前环境不符")
    installed_path = destination / "installed.json"
    installed = json.loads(installed_path.read_text(encoding="utf-8")) if installed_path.exists() else {}
    hashes = {}
    with tempfile.TemporaryDirectory(prefix="rulekit-compiler-", dir=destination.parent) as staging:
        pending = []
        for name, entry in plan["compilers"].items():
            filename = asset_name(name, entry["version"], plan["platform"])
            if entry["asset"] != filename or entry["url"] != f"https://github.com/{entry['repository']}/releases/download/{entry['version']}/{filename}":
                raise ValueError(f"{name}: 版本清单附件信息不一致")
            target = destination / (name + (".exe" if plan["platform"] == "windows" else ""))
            digest = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
            if digest and installed.get("cache_key") == plan["cache_key"] and installed.get("binary_sha256", {}).get(name) == digest:
                hashes[name] = digest
                print(f"[cache] {name} {entry['version']}: {target}")
                continue
            payload = fetch(entry["url"])
            if entry.get("digest") and "sha256:" + hashlib.sha256(payload).hexdigest() != entry["digest"]:
                raise ValueError(f"{name}: 下载文件 SHA-256 校验失败")
            executable = unpack(name, filename, payload, plan["platform"])
            if not executable:
                raise ValueError(f"{name}: 可执行文件为空")
            temp = Path(staging) / target.name
            temp.write_bytes(executable)
            temp.chmod(0o755)
            pending.append((temp, target))
            hashes[name] = hashlib.sha256(executable).hexdigest()
            print(f"[download] {name} {entry['version']}: {target}")
        # 两个附件均成功后再替换本地文件，下载失败不留下半套新版本。
        for temp, target in pending:
            os.replace(temp, target)
    write_json(installed_path, {**plan, "binary_sha256":hashes})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path(__file__).resolve().parents[1]/"config/compilers.yaml")
    parser.add_argument("--output", type=Path, help="编译器安装目录")
    parser.add_argument("--resolve-only", action="store_true", help="只查询最新正式版，不下载编译器")
    parser.add_argument("--lock", type=Path, help="写出本轮版本/附件解析清单")
    parser.add_argument("--resolved", type=Path, help="按已解析清单安装，不再次查询，避免同轮版本漂移")
    parser.add_argument("--github-output", type=Path, help="写入 Actions cache_key 与版本输出")
    args = parser.parse_args(argv)
    if args.resolved and args.resolve_only:
        parser.error("--resolved 与 --resolve-only 不能同时使用")
    if not args.resolve_only and not args.output:
        parser.error("安装需要 --output")
    try:
        plan = json.loads(args.resolved.read_text(encoding="utf-8")) if args.resolved else resolve(read_config(args.config))
        if args.lock:
            write_json(args.lock, plan)
        if args.github_output:
            with args.github_output.open("a", encoding="utf-8") as stream:
                stream.write(f"cache_key={plan['cache_key']}\n")
                for name, entry in plan["compilers"].items():
                    stream.write(f"{name.replace('-', '_')}_version={entry['version']}\n")
        for name, entry in plan["compilers"].items():
            print(f"[resolved] {name}: {entry['version']}")
        if not args.resolve_only:
            install(plan, args.output)
        return 0
    except (ValueError, OSError, RuntimeError) as error:
        print(f"编译器准备失败: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

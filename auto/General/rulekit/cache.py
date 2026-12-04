"""按阶段及内容寻址的可丢弃缓存；缺失、旧版、损坏均回退到重新计算。"""
import json
from .fingerprints import digest, encoded
from .sources import atomic_write


class BuildCache:
    def __init__(self, directory, enabled=True):
        self.directory, self.enabled = directory, enabled

    def get(self, stage, key):
        if not self.enabled:
            return None
        path = self.directory / stage / (key + ".json")
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
            if (entry["schema"] != 1 or entry["key"] != key
                    or digest(entry["value"]) != entry["sha256"]):
                return None
            return entry["value"]
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def put(self, stage, key, value):
        if self.enabled:
            atomic_write(self.directory / stage / (key + ".json"),
                         encoded({"schema": 1, "key": key, "sha256": digest(value), "value": value}))

    def binary(self, key):
        if not self.enabled:
            return None
        metadata = self.get("compile", key)
        try:
            data = (self.directory / "compile" / (key + ".bin")).read_bytes()
            return data if data and metadata and digest(data) == metadata["sha256"] else None
        except (OSError, KeyError, TypeError):
            return None

    def put_binary(self, key, data):
        if self.enabled:
            atomic_write(self.directory / "compile" / (key + ".bin"), data)
            self.put("compile", key, {"sha256": digest(data)})

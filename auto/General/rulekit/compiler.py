"""编译器身份验证和可复用的二进制缓存；不参与过滤和格式转换。"""
from pathlib import Path
import shutil
import subprocess
import sys
from .fingerprints import digest, stable_text
from .sources import atomic_write


class Compiler:
    def __init__(self, binaries, cache, implementation):
        self.binaries, self.cache, self.implementation = binaries, cache, implementation
        self.identities = {}
        self.versions = {}
        self.built = self.reused = 0

    def identity(self, app):
        if app not in self.identities:
            binary = self.binaries.get(app) or shutil.which(app)
            if not binary:
                raise FileNotFoundError(f"缺少 {app} 编译器，请安装或指定 --{app}-bin")
            binary = Path(binary).resolve()
            version = subprocess.run([str(binary), "-v" if app == "mihomo" else "version"],
                                     capture_output=True, encoding="utf-8", errors="replace", timeout=30, check=True)
            self.versions[app] = version.stdout.strip()
            self.identities[app] = (str(binary), digest(binary.read_bytes()), self.versions[app])
        return self.identities[app]

    def prepare(self, app, adapter, source, target, info):
        binary, binary_hash, version = self.identity(app)
        command = adapter.compile_command(binary, source, target, info.get("behavior"))
        # 临时 staging 路径每次不同；只移除已知输入/输出/可执行路径，保留所有实际参数。
        flags = ["<input>" if str(x) == str(source) else "<output>" if str(x) == str(target)
                 else "<binary>" if str(x) == binary else str(x) for x in command]
        key = digest({"code": self.implementation, "app": app, "platform": sys.platform,
                      "binary": binary_hash, "version": version, "flags": flags,
                      "input": digest(stable_text(source.read_bytes()))})
        cached = self.cache.binary(key)
        if cached is not None:
            atomic_write(target, cached)
            self.finish(info, target)
            self.reused += 1
            return None
        return command, target, info, key

    @staticmethod
    def finish(info, target):
        info["compiled"] = True
        info["binary"] = Path(info["path"]).with_suffix(target.suffix).as_posix()

    @staticmethod
    def run(task):
        command, target, info = task[:3]
        process = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace", timeout=300)
        if process.returncode or not target.is_file() or not target.stat().st_size:
            raise RuntimeError(f"编译失败 {info['path']}: {process.stdout}\n{process.stderr}")
        Compiler.finish(info, target)

    def compile(self, task):
        self.run(task)
        self.cache.put_binary(task[3], task[1].read_bytes())
        return task

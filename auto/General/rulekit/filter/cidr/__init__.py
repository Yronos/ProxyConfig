"""CIDR 公共入口：Python 负责协议，Node.js 负责集合运算。"""
import json
from pathlib import Path
import shutil
import subprocess
from ...model import parse


def operate(rules, references, operation):
    """返回 CIDR Rule 列表；非 IP 规则由调用者记录，空集合也遵循集合语义。"""
    if operation not in {"difference", "intersection"}:
        raise ValueError(f"未知 CIDR 操作: {operation}")
    node = shutil.which("node")
    if not node:
        raise FileNotFoundError("CIDR 集合运算需要 Node.js 和 filter/cidr 下的 npm ci")
    payload = {"source": [r.value for r in rules if r.kind in {"IP-CIDR", "IP-CIDR6"}],
               "reference": [r.value for r in references if r.kind in {"IP-CIDR", "IP-CIDR6"}],
               "operation": operation}
    process = subprocess.run([node, str(Path(__file__).with_name("operate.mjs"))],
                             input=json.dumps(payload), encoding="utf-8", capture_output=True, timeout=300)
    if process.returncode:
        raise RuntimeError(f"CIDR 运算失败: {process.stderr}")
    values = json.loads(process.stdout)
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise ValueError("CIDR 工具输出必须为字符串数组")
    return parse("\n".join(values), "cidr")

#!/usr/bin/env python3
"""新版统一入口：python auto/build.py --help。旧脚本保持原样便于对比。"""
from pathlib import Path
import sys

# 不导入旧 General/__init__.py；旧 io.py 含空字节，留待用户对比后迁移。
sys.path.insert(0, str(Path(__file__).resolve().parent / "General"))
from rulekit.cli import main

if __name__ == "__main__":
    raise SystemExit(main())

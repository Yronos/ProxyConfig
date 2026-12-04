#!/usr/bin/env python3
"""统一入口：python auto/build.py --help；使用说明见 General/README_V2.md。"""
from pathlib import Path
import sys

# 以稳定包名加载公共实现；不依赖任何历史脚本。
sys.path.insert(0, str(Path(__file__).resolve().parent / "General"))
from rulekit.cli import main

if __name__ == "__main__":
    raise SystemExit(main())

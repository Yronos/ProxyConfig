"""命令行界面；默认只生成隔离产物，不提交、不推送、不覆盖 rules/。"""
import argparse
import json
from pathlib import Path
import sys
import subprocess
from .config import load, plan
from .pipeline import Builder, output_transaction


def main(argv=None):
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "auto/General/config/pipeline.json")
    parser.add_argument("--root", type=Path, default=root, help="本地输入的仓库根目录")
    parser.add_argument("--output", type=Path, help="隔离输出目录，默认 auto/General/.build/current")
    parser.add_argument("--profile", choices=["full", "local"], default="full", help="local 仅转换仓库现有文件；full 重建过滤任务")
    parser.add_argument("--jobs", help="逗号分隔的任务 ID，自动包含依赖")
    parser.add_argument("--target", action="append", choices=["mihomo", "sing-box"], help="可重复指定；默认两个应用")
    parser.add_argument("--offline", action="store_true", help="远程输入只读取已有缓存")
    parser.add_argument("--compile", action="store_true", help="调用 mihomo / sing-box 生成二进制")
    parser.add_argument("--rebuild", action="store_true", help="本轮禁用计算/编译缓存；下载缓存另由 network 配置控制")
    parser.add_argument("--mihomo-bin", help="mihomo 编译器路径")
    parser.add_argument("--sing-box-bin", help="sing-box 编译器路径")
    parser.add_argument("--sukka-dir", type=Path, help="可选的上游检出目录，仅读取，不修改")
    parser.add_argument("--plan", action="store_true", help="校验配置并显示任务顺序，不下载、不写入")
    args = parser.parse_args(argv)
    try:
        if args.profile == "local" and args.jobs:
            raise ValueError("--jobs 仅用于 full 模式")
        config = load(args.config)
        selected = [x.strip() for x in args.jobs.split(",") if x.strip()] if args.jobs else None
        order = plan(config, selected) if args.profile == "full" else []
        if args.plan:
            print(json.dumps({"jobs": order, "conversions": len(config.get("conversions", [])), "output": str(args.output or config['output_root'])}, ensure_ascii=False, indent=2))
            return 0
        destination = (args.root / (args.output or config["output_root"])).resolve()
        builder = Builder(config, args.root, offline=args.offline, compile=args.compile, targets=args.target,
                          binaries={k: v for k, v in {"mihomo": args.mihomo_bin, "sing-box": args.sing_box_bin}.items() if v}, rebuild=args.rebuild)
        with output_transaction(destination, args.root) as stage:
            report = builder.build(stage, profile=args.profile, selected=selected, upstream=args.sukka_dir)
        unsupported = sum(len(x) for x in report["unsupported"].values())
        print(f"完成: {len(report['files'])} 个文件 -> {destination}")
        print(f"任务: {len(report['order'])}；输入源: {len(report['inputs'])}；编译成功: {sum(x['compiled'] for x in report['artifacts'])}")
        print(f"不支持的规则: {unsupported} 条（按输出统计），详见 build-report.json")
        print("增量统计: " + json.dumps(report["incremental"], ensure_ascii=False))
        return 0
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"构建失败: {error}", file=sys.stderr)
        return 1

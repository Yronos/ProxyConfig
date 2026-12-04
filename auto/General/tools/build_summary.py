"""将本轮完整审计报告的缓存统计写入 Actions 摘要。"""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding='utf-8'))
    lines = ['## Rules 构建', '', '| 阶段 | 重新计算 | 已校验复用 |', '| --- | ---: | ---: |']
    for stage, values in report.get('incremental', {}).items():
        lines.append(f"| {stage} | {values['built']} | {values['reused']} |")
    lines += ['', f"完整文件数：{len(report['files'])}；输入源：{len(report['inputs'])}；构建耗时：{report.get('elapsed_seconds', '—')} 秒。",
              '', '本轮审计报告保存在 Actions 产物；仓库 `_meta` 表示最近一次有意义发布。', '']
    with args.output.open('a', encoding='utf-8') as stream:
        stream.write('\n'.join(lines))


if __name__ == '__main__':
    main()

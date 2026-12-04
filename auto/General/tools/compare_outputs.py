#!/usr/bin/env python3
"""只读比较新旧产物。规则列表忽略注释/顺序，JSON 忽略缩进，其他格式比较字节。"""
import argparse
import json
from pathlib import Path


def compare(original, generated, strict=False):
    changes = []
    for path in sorted((generated / 'rules').rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(generated)
        old = original / relative
        entry = {'path': relative.as_posix()}
        if not old.exists():
            entry['status'] = 'new'
        elif strict:
            entry['status'] = 'same' if path.read_bytes() == old.read_bytes() else 'changed'
        elif path.suffix in {'.list', '.conf', '.txt'}:
            def rules(p):
                return {line.strip() for line in p.read_text(encoding='utf-8-sig').splitlines()
                        if line.strip() and not line.lstrip().startswith(('#', '//', ';'))}
            before, after = rules(old), rules(path)
            entry.update(status='same' if before == after else 'changed',
                         before=len(before), after=len(after), added=len(after-before), removed=len(before-after))
        elif path.suffix == '.json':
            entry['status'] = 'same' if json.loads(path.read_text(encoding='utf-8-sig')) == json.loads(old.read_text(encoding='utf-8-sig')) else 'changed'
        else:
            entry['status'] = 'same' if path.read_bytes() == old.read_bytes() else 'changed'
        changes.append(entry)
    if strict:
        for path in sorted((original / 'rules').rglob('*')):
            if path.is_file() and not (generated / path.relative_to(original)).is_file():
                changes.append({'path': path.relative_to(original).as_posix(), 'status': 'missing'})
    statuses = ['same', 'changed', 'new'] + (['missing'] if strict else [])
    return {'summary': {status:sum(c['status'] == status for c in changes) for status in statuses}, 'files':changes}


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', type=Path, default=root)
    parser.add_argument('--generated', type=Path, required=True)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--strict', action='store_true', help='逐字节比较并检查缺失文件；不忽略顺序、注释或格式')
    args = parser.parse_args()
    if not (args.generated / 'rules').is_dir():
        parser.error('generated 目录没有 rules 子目录')
    result = compare(args.original.resolve(), args.generated.resolve(), args.strict)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result['summary'], ensure_ascii=False))
    if args.strict and any(result['summary'].get(status) for status in ('changed', 'new', 'missing')):
        raise SystemExit(1)

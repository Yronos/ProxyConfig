#!/usr/bin/env python3
"""校验完整产物；默认仅预览，--apply 才在干净 Git checkout 中提交并正常推送。"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.config import load, plan
from rulekit.sources import atomic_write, safe_path
from rulekit.fingerprints import stable_text

MANIFEST = 'rules/_meta/rulekit-manifest.json'
METADATA = ('build-report.json', 'mihomo-providers.json', 'compiler-lock.json')


def publication_properties(report):
    """影响发布行为的属性；运行编号、计时、输入原文摘要留在本轮审计产物。"""
    keys = ('targets', 'artifacts', 'aliases', 'unsupported', 'allowed_unsupported', 'compiler_sha256')
    return {key: report.get(key, [] if key in {'targets', 'artifacts'} else {}) for key in keys}


def compiler_properties(lock):
    return {key: value for key, value in lock.items() if key != 'resolved_at'}


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True,
                          capture_output=True, text=True, encoding='utf-8').stdout.strip()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rule_path(name):
    path = PurePosixPath(name)
    if (not isinstance(name, str) or '\\' in name or any(ord(c) < 32 for c in name)
            or path.is_absolute() or path.as_posix() != name or '..' in path.parts
            or len(path.parts) < 2 or path.parts[0] != 'rules'
            or any(part.startswith('.') for part in path.parts)):
        raise ValueError(f'非法发布路径: {name!r}')
    if path.parts[1] in {'Anywhere', 'GeoIP'}:
        raise ValueError(f'不属于此流水线的路径: {name}')
    return name


def file_at(root, name):
    path = safe_path(root, rule_path(name))
    # 不通过链接写入仓库内的其他源文件。
    current = Path(root)
    for part in PurePosixPath(name).parts:
        current /= part
        if current.is_symlink():
            raise ValueError(f'发布路径不允许符号链接: {name}')
    return path


def publication_plan(bundle, root, expected_commit):
    bundle, root = Path(bundle).resolve(), Path(root).resolve()
    report = read(bundle / 'build-report.json')
    if not re.fullmatch('[0-9a-f]{40,64}', expected_commit):
        raise ValueError('必须指定完整源提交 ID')
    if (report.get('profile') != 'full' or not report.get('complete')
            or not report.get('compile_requested') or set(report.get('targets', [])) != {'mihomo', 'sing-box'}):
        raise ValueError('只允许发布两个客户端都已编译、包含上游的完整 full 构建')
    provenance = report.get('provenance', {})
    if provenance.get('source_commit') != expected_commit:
        raise ValueError('产物源提交与待发布提交不同')
    if not re.fullmatch('[0-9a-f]{40,64}', provenance.get('upstream_commit') or ''):
        raise ValueError('缺少上游检出提交 ID')
    if git(root, 'rev-parse', 'HEAD') != expected_commit:
        raise ValueError('发布 checkout 与构建源提交不同，需要重新构建')
    if report.get('unexpected_unsupported'):
        raise ValueError('存在未审核的转换遗漏')
    config = load(root / 'auto/General/config/pipeline.json')
    if hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest() != report.get('config_sha256'):
        raise ValueError('构建配置与发布配置不同')
    if report.get('order') != plan(config) or set(report.get('jobs', {})) != set(plan(config)):
        raise ValueError('任务不完整')
    for base, values in report.get('unsupported', {}).items():
        allowed = config.get('allowed_unsupported', {}).get(base, {})
        if set(values) - set(allowed.get('rules', [])) or not allowed.get('reason'):
            raise ValueError(f'转换遗漏不在当前显式例外内: {base}')
    compilers = read(bundle / 'compiler-lock.json').get('compilers', {})
    for app in ('mihomo', 'sing-box'):
        version = compilers.get(app, {}).get('version', '').removeprefix('v')
        if not version or version not in report.get('compilers', {}).get(app, ''):
            raise ValueError(f'{app} 编译器记录与锁文件不一致')
    files = report.get('files', {})
    if not files:
        raise ValueError('产物清单为空')
    protected = set()
    for location in report.get('inputs', {}):
        if location.startswith('rules/'):
            protected.add(location)
        elif location.startswith('native:rules/') and '/manual/' in location:
            protected.add(location[7:])
    payloads = {}
    for name, expected in files.items():
        if name.startswith('rules/_meta/'):
            raise ValueError('规则输出不能占用发布元数据目录')
        source = file_at(bundle, name)
        if not source.is_file() or sha(source) != expected:
            raise ValueError(f'产物缺失或摘要不符: {name}')
        if name in protected:
            if '/manual/' not in name:
                raise ValueError(f'产物试图覆盖独立输入源: {name}')
            continue
        if '/manual/' in name and source.suffix not in {'.mrs', '.srs'}:
            raise ValueError(f'不允许接管手写源文件: {name}')
        payloads[name] = source.read_bytes()
    actual = {p.relative_to(bundle).as_posix() for p in (bundle / 'rules').rglob('*') if p.is_file()}
    if actual != set(files):
        raise ValueError('产物目录与清单不一致')
    for item in report.get('artifacts', []):
        if item['path'] not in files:
            raise ValueError('规则集未列入文件清单')
        if item.get('compile_required') and (not item.get('compiled') or item.get('binary') not in files):
            raise ValueError(f'二进制未完整编译: {item["path"]}')
    for name in METADATA:
        payloads['rules/_meta/' + name] = (bundle / name).read_bytes()
    previous_path = file_at(root, MANIFEST)
    previous = read(previous_path) if previous_path.is_file() else {'version': 1, 'files': {}}
    if previous.get('version') != 1 or not isinstance(previous.get('files'), dict):
        raise ValueError('旧所有权清单无效')
    # 原始快照/原生规则只变已知日期注释时，保留最近一次有意义发布的完整原文。
    # 只复用摘要仍与所有权清单一致的仓库文件；本轮 bundle 始终保留实际抓取版本。
    retained = {}
    dated = set(report.get('snapshots', [])) | {item['path'] for item in report.get('artifacts', []) if item.get('native')}
    for name in dated & payloads.keys():
        current = file_at(root, name)
        if not current.is_file():
            continue
        old, new = current.read_bytes(), payloads[name]
        if (old != new and hashlib.sha256(old).hexdigest() == previous['files'].get(name)
                and stable_text(old) == stable_text(new)):
            retained[name] = {'fetched_sha256': hashlib.sha256(new).hexdigest(),
                              'published_sha256': hashlib.sha256(old).hexdigest()}
            payloads[name] = old
    deletions = []
    for name, expected in previous['files'].items():
        file_at(root, name)
        if name in payloads or name in protected:
            continue
        if '/manual/' in name and Path(name).suffix not in {'.mrs', '.srs'}:
            raise ValueError('旧清单包含手写源文件')
        current = file_at(root, name)
        if current.exists():
            if sha(current) != expected:
                raise ValueError(f'待清理旧产物被手工改动，拒绝删除: {name}')
            deletions.append(name)
    for name, entry in config.get('compatibility', {}).get('retired', {}).items():
        if name in payloads or name in protected:
            continue
        current = file_at(root, name)
        if current.is_file():
            if sha(current) != entry['sha256']:
                raise ValueError(f'待退役兼容文件与审核快照不同: {name}')
            deletions.append(name)
    # 所有完整性/所有权校验先完成，再判断发布是否为空操作。
    content_changed = any(not file_at(root, name).is_file() or file_at(root, name).read_bytes() != data
                          for name, data in payloads.items() if not name.startswith('rules/_meta/'))
    metadata_ready = previous_path.is_file() and all(file_at(root, 'rules/_meta/' + name).is_file() for name in METADATA)
    if metadata_ready and not content_changed and not deletions:
        old_report = read(file_at(root, 'rules/_meta/build-report.json'))
        old_lock = read(file_at(root, 'rules/_meta/compiler-lock.json'))
        ownership_valid = set(previous['files']) == set(payloads) and all(
            file_at(root, name).is_file() and sha(file_at(root, name)) == value for name, value in previous['files'].items())
        if (ownership_valid and publication_properties(old_report) == publication_properties(report)
                and compiler_properties(old_lock) == compiler_properties(read(bundle / 'compiler-lock.json'))
                and file_at(root, 'rules/_meta/mihomo-providers.json').read_bytes() == payloads['rules/_meta/mihomo-providers.json']):
            return {}, []
    if retained:
        published_report = {**report, 'files': {**report['files'], **{name: entry['published_sha256'] for name, entry in retained.items()}},
                            'publication': {'retained_date_only': retained}}
        payloads['rules/_meta/build-report.json'] = (json.dumps(published_report, ensure_ascii=False, indent=2) + '\n').encode()
    manifest = {'version': 1, 'source_commit': expected_commit,
                'upstream_commit': provenance['upstream_commit'],
                'files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(payloads.items())}}
    payloads[MANIFEST] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    changed = {name: data for name, data in payloads.items()
               if not file_at(root, name).is_file() or file_at(root, name).read_bytes() != data}
    return changed, sorted(set(deletions))


def apply_files(root, changed, deleted):
    # 全部校验在修改前完成；Git checkout 是隔离的发布工作区。
    for name, data in changed.items():
        atomic_write(file_at(root, name), data)
    for name in deleted:
        file_at(root, name).unlink()


def publish(bundle, root, expected_commit, branch='main', apply=False):
    root = Path(root).resolve()
    if git(root, 'status', '--porcelain', '--untracked-files=normal'):
        raise ValueError('发布必须使用干净的 Git checkout')
    changed, deleted = publication_plan(bundle, root, expected_commit)
    print(json.dumps({'updated': sorted(changed), 'deleted': deleted, 'apply': apply}, ensure_ascii=False))
    if not apply or not (changed or deleted):
        return
    git(root, 'fetch', 'origin', branch)
    if git(root, 'rev-parse', 'FETCH_HEAD') != expected_commit:
        raise ValueError('远端分支已更新，拒绝发布旧输入产物；请重新运行完整构建')
    apply_files(root, changed, deleted)
    # 不使用 git add rules，防止夹带其他工作流和输入源文件。
    names = sorted(set(changed) | set(deleted))
    result = subprocess.run(['git', '-C', str(root), 'add', '--pathspec-from-file=-', '--pathspec-file-nul'],
                            input=b'\0'.join(name.encode() for name in names) + b'\0', capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace'))
    git(root, '-c', 'user.name=github-actions[bot]', '-c', 'user.email=github-actions[bot]@users.noreply.github.com',
        'commit', '-m', 'chore: publish verified rules v2 [skip ci]')
    # 绝不 force/rebase；构建后任何远端变动都由正常非快进拒绝保护。
    git(root, 'push', 'origin', f'HEAD:refs/heads/{branch}')
    print('Published commit: ' + git(root, 'rev-parse', 'HEAD'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generated', type=Path, required=True)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--expected-commit', required=True)
    parser.add_argument('--branch', choices=['main'], default='main')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        publish(args.generated, args.root, args.expected_commit, args.branch, args.apply)
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f'发布中止: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

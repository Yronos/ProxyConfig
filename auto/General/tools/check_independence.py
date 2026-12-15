"""仅复制活动实现、配置及必要输入，在临时目录验证真实入口的独立构建。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

GENERAL = Path(__file__).resolve().parents[1]
ROOT = GENERAL.parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.config import load, producer


def local_input_paths(config):
    """按 local 构建的读取方式准备输入，job 引用只需要已有的输出快照。"""
    paths = set()
    for conversion in config['conversions']:
        if not conversion.get('local', True):
            continue
        source = conversion['source']
        ident = producer(source, config)
        job = config['jobs'].get(ident)
        if job and not job.get('enabled', True):
            continue
        if job and not job.get('output') and not conversion.get('local_source'):
            inputs = job['sources'] + job.get('references', [])
        else:
            inputs = [conversion.get('local_source', source)]
        for item in inputs:
            if 'path' in item:
                paths.add(item['path'])
            elif 'job' in item:
                snapshot = config['jobs'].get(item['job'], {}).get('output')
                if not snapshot:
                    raise ValueError(f"local 需要依赖任务 {item['job']} 的已有 output；请改用 full")
                paths.add(snapshot)
    return paths


def main():
    config = load(GENERAL / 'config/pipeline.yaml')
    with tempfile.TemporaryDirectory(prefix='rulekit-independent-') as temporary:
        isolated = Path(temporary)
        # 只复制活动实现，避免从工作区的其他文件或历史目录意外读取依赖。
        for relative in ('auto/General/rulekit', 'auto/General/config', 'auto/mihomo', 'auto/sing-box'):
            shutil.copytree(ROOT / relative, isolated / relative, ignore=shutil.ignore_patterns('__pycache__', 'node_modules'))
        shutil.copy2(ROOT / 'auto/build.py', isolated / 'auto/build.py')
        paths = local_input_paths(config)
        for item in config.get('manual', []):
            paths.update(path.relative_to(ROOT).as_posix() for path in ROOT.glob(item['glob']))
        for relative in paths:
            destination = isolated / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)
        for flags in (['--plan'], ['--profile', 'local', '--offline']):
            process = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(isolated / 'auto/build.py'), *flags],
                                     cwd=isolated, capture_output=True, text=True, encoding='utf-8', timeout=120)
            if process.returncode:
                raise RuntimeError(process.stdout + process.stderr)
        report = json.loads((isolated / config['output_root'] / 'build-report.json').read_text(encoding='utf-8'))
        if not report['files']:
            raise RuntimeError('独立性检查没有生成任何转换产物')
        print(f"Build independence passed: {len(report['files'])} files built from active code, configuration and inputs only.")


if __name__ == '__main__':
    main()

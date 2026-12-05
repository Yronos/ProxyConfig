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
from rulekit.config import load


def main():
    config = load(GENERAL / 'config/pipeline.yaml')
    with tempfile.TemporaryDirectory(prefix='rulekit-independent-') as temporary:
        isolated = Path(temporary)
        # 只复制活动实现，避免从工作区的其他文件或历史目录意外读取依赖。
        for relative in ('auto/General/rulekit', 'auto/General/config', 'auto/mihomo', 'auto/sing-box'):
            shutil.copytree(ROOT / relative, isolated / relative, ignore=shutil.ignore_patterns('__pycache__', 'node_modules'))
        shutil.copy2(ROOT / 'auto/build.py', isolated / 'auto/build.py')
        paths = {item['source']['path'] for item in config['conversions']
                 if item.get('local', True) and 'path' in item['source']}
        for conversion in config['conversions']:
            if not conversion.get('local', True):
                continue
            if conversion.get('local_source', {}).get('path'):
                paths.add(conversion['local_source']['path'])
            elif conversion['source'].get('job'):
                job = config['jobs'][conversion['source']['job']]
                paths.update(source['path'] for source in job['sources'] + job.get('references', []) if 'path' in source)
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

"""离线运行示例并核对预期；默认覆盖 CIDR，纯 Python 环境可用 --no-cidr。"""
import argparse
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.api import filter_text, convert_rules, cidr_operate, parse
from rulekit.cli import main as build
from rulekit.config import load
from rulekit.pipeline import Builder, output_transaction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-cidr', action='store_true')
    args = parser.parse_args()
    cases = json.loads(Path(__file__).with_name('scenarios.json').read_text(encoding='utf-8'))
    for case in cases:
        result, stats = filter_text(case['input'], case['policy'], format=case.get('format', 'rules'), references=case.get('references', ''))
        actual = [r.render() for r in result]
        if actual != case['expected']:
            raise AssertionError(f"{case['id']}: {actual} != {case['expected']}")
        print(f"[example] {case['id']}: {stats['input']} -> {stats['output']}")
    for app in ('mihomo', 'sing-box'):
        artifacts, skipped = convert_rules(parse('DOMAIN,example.test'), app)
        if not artifacts or skipped:
            raise AssertionError('基本转换示例失败')
    if not args.no_cidr:
        source, references = parse('192.0.2.0/24', 'cidr'), parse('192.0.2.0/25', 'cidr')
        for operation, expected in [('difference', '192.0.2.128/25'), ('intersection', '192.0.2.0/25')]:
            actual = cidr_operate(source, references, operation)
            if [r.value for r in actual] != [expected]:
                raise AssertionError(f'CIDR {operation}: {actual}')
            print(f'[example] CIDR {operation}: {expected}')
    with redirect_stdout(io.StringIO()):
        if build(['--config', str(GENERAL / 'examples/pipeline.json'), '--offline']):
            raise AssertionError('复制配方示例失败')
        if build(['--config', str(GENERAL / 'examples/file-filtering/pipeline.json'), '--offline']):
            raise AssertionError('完整文件过滤示例失败')
    expected = json.loads((GENERAL / 'examples/file-filtering/expected.json').read_text(encoding='utf-8'))
    for ident, lines in expected.items():
        text = (GENERAL / f'.build/file-filtering/rules/examples/{ident}.list').read_text(encoding='utf-8')
        actual = [line for line in text.splitlines() if line and not line.startswith('#')]
        if actual != lines:
            raise AssertionError(f'{ident}: {actual} != {lines}')
        print(f'[example] {ident}: {len(actual)} exact source lines')
    # 自包含依赖/原生格式/独立转换示例，临时目录内不需要真实上游。
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root / 'input.list').write_text('DOMAIN,a.test\nDOMAIN,b.test\n', encoding='utf-8')
        (root / 'native.json').write_text('{"version":2,"rules":[{"domain":["native.test"]}]}', encoding='utf-8')
        config = {'version': 2, 'output_root': 'out', 'cache_dir': 'cache', 'targets': ['sing-box'],
                  'jobs': [{'id': 'base', 'sources': [{'path': 'input.list'}], 'output': 'rules/base.list', 'filter': {'remove': ['DOMAIN,b.test']}},
                           {'id': 'dependent', 'sources': [{'job': 'base'}], 'output': 'rules/dependent.list'}],
                  'conversions': [{'source': {'path': 'input.list'}, 'filter': {'remove': ['DOMAIN,a.test']}, 'outputs': {'sing-box': 'rules/sing-box/standalone'}}],
                  'manual': [{'app': 'sing-box', 'glob': 'native.json'}]}
        (root / 'config.json').write_text(json.dumps(config), encoding='utf-8')
        reports = []
        for _ in range(2):
            with redirect_stdout(io.StringIO()), output_transaction(root / 'out', root) as stage:
                reports.append(Builder(load(root / 'config.json'), root, offline=True).build(stage))
        if reports[0]['files'] != reports[1]['files'] or reports[1]['incremental']['filter']['built']:
            raise AssertionError('依赖或增量示例失败')
        for name, expected in [('base', 'a.test'), ('dependent', 'a.test'), ('standalone', 'b.test')]:
            actual = json.loads((root / f'out/rules/sing-box/{name}.json').read_text())
            if actual['rules'] != [{'domain': [expected]}]:
                raise AssertionError(f'{name}: 输出与预期不同')
    print('Examples passed: recipes, public API, dependencies, native JSON, standalone conversion and repeated builds.')


if __name__ == '__main__':
    main()

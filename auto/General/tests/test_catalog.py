"""统计目录：计数口径、完整集/子集、兼容地址与增量构建一致性。"""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.catalog import cell, count_sing_box
from rulekit.compiler import Compiler
from rulekit.config import load
from rulekit.model import parse
from rulekit.pipeline import Builder, output_transaction


class CatalogTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / 'input.list'
        self.source.write_text('DOMAIN,a.test\nDOMAIN-SUFFIX,b.test\nDOMAIN-KEYWORD,video\n'
                               'IP-CIDR,192.0.2.0/24,no-resolve\nURL-REGEX,^https://example/\n', encoding='utf-8')
        self.config = {'version': 2, 'output_root': 'out', 'cache_dir': 'cache',
                       'targets': ['mihomo', 'sing-box'],
                       'jobs': [{'id': 'mixed', 'sources': [{'path': 'input.list'}], 'output': 'rules/mixed.list'}],
                       'compatibility': {'mihomo': {'rules/mihomo/mixed': 'domain'},
                                         'aliases': {'rules/mihomo/old.yaml': 'rules/mihomo/mixed.yaml',
                                                     'rules/mihomo/old.mrs': 'rules/mihomo/mixed.mrs'}}}

    def build(self, *, compile=False, selected=None):
        config = self.root / 'pipeline.json'
        values = {key: value for key, value in self.config.items() if key != 'compatibility'}
        values['compatibility_file'] = 'compatibility.json'
        (self.root / 'compatibility.json').write_text(json.dumps(self.config['compatibility']), encoding='utf-8')
        config.write_text(json.dumps(values), encoding='utf-8')
        with redirect_stdout(io.StringIO()), output_transaction(self.root / 'out', self.root) as stage:
            return Builder(load(config), self.root, offline=True, compile=compile).build(stage, selected=selected)

    def catalog(self, app=None):
        return (self.root / 'out/rules' / (f'{app}/catalog.md' if app else 'catalog.md')).read_text(encoding='utf-8')

    def test_complete_rules_count_once_and_aliases_are_separate(self):
        def compile_cached(compiler, app, adapter, source, target, info):
            target.write_bytes(b'fake-binary')
            Compiler.finish(info, target)
        with patch.object(Compiler, 'prepare', compile_cached):
            report = self.build(compile=True)
        for app in ('mihomo', 'sing-box'):
            self.assertEqual(report['catalogs'][f'rules/{app}/catalog.md'],
                             {'rule_sets': 1, 'rules': 4, 'skipped': 1, 'removed': 0, 'removed_unknown': 0})
        mihomo = self.catalog('mihomo')
        self.assertIn('[mixed](mixed.full.yaml)', mihomo)
        self.assertIn('[YAML domain 子集 2](mixed.yaml)', mihomo)
        self.assertIn('[MRS domain 子集 2](mixed.mrs)', mihomo)
        self.assertIn('[MRS ipcidr 子集 1](mixed.ipcidr.mrs)', mihomo)
        self.assertIn('## 兼容地址', mihomo)
        self.assertIn('[MRS](old.mrs)', mihomo)
        self.assertIn('[SRS](mixed.srs)', self.catalog('sing-box'))
        self.assertEqual(report['catalogs']['rules/catalog.md']['rules'], 5)
        for name in report['catalogs']:
            self.assertEqual(report['files'][name], hashlib.sha256((self.root / 'out' / name).read_bytes()).hexdigest())

    def test_native_logical_groups_count_values_without_mutating_sources(self):
        data = {'version': 2, 'rules': [{'type': 'logical', 'mode': 'and', 'invert': True,
                 'rules': [{'domain': ['a.test', 'b.test'], 'port': [443]},
                           {'type': 'logical', 'mode': 'or', 'rules': [
                               {'domain_suffix': 'c.test'}, {'ip_is_private': True}]}]}]}
        self.assertEqual(count_sing_box(data), 5)
        self.assertEqual(count_sing_box({'rules': []}), 0)
        native = self.root / 'rules/sing-box/manual/native.json'
        native.parent.mkdir(parents=True)
        original = json.dumps(data).encode()
        native.write_bytes(original)
        self.config['manual'] = [{'glob': 'rules/sing-box/manual/*.json', 'app': 'sing-box'}]
        report = self.build()
        self.assertEqual(report['catalogs']['rules/sing-box/catalog.md']['rules'], 9)
        self.assertIn('| [manual/native](manual/native.json) | 手写原生规则 | 5 | 0 | 0 |', self.catalog('sing-box'))
        self.assertEqual(native.read_bytes(), original)
        self.assertEqual((self.root / 'out/rules/sing-box/manual/native.json').read_bytes(), original)

    def test_empty_outputs_and_uncompiled_preview_do_not_link_missing_binaries(self):
        self.config['jobs'][0]['filter'] = {'drop_types': ['*']}
        report = self.build()
        for app in ('mihomo', 'sing-box'):
            self.assertEqual(report['catalogs'][f'rules/{app}/catalog.md']['rules'], 0)
            self.assertNotIn('.mrs)', self.catalog(app))
            self.assertNotIn('.srs)', self.catalog(app))

    def test_warm_build_and_date_only_changes_keep_catalog_bytes(self):
        first = self.build()
        self.source.write_text('# Last Updated: 2026-12-05T12:00:00Z\n' + self.source.read_text(), encoding='utf-8')
        second = self.build()
        self.assertEqual(first['files'], second['files'])
        self.assertEqual(second['incremental']['filter']['built'], 0)
        self.assertEqual(second['incremental']['convert']['built'], 0)

    def test_partial_build_escapes_names_and_lists_only_actual_outputs(self):
        self.config['jobs'].append({'id': 'other', 'sources': [{'path': 'input.list'}], 'output': 'rules/other.list'})
        self.config['jobs'][0]['output'] = 'rules/custom/a [b].list'
        self.config['compatibility'] = {}
        report = self.build(selected=['mixed'])
        self.assertNotIn('other.list', self.catalog())
        self.assertIn('a%20%5Bb%5D.list', self.catalog())
        self.assertIn('a &#91;b&#93;.list', self.catalog())
        self.assertEqual(cell('a | b\n<script>'), 'a &#124; b &lt;script&gt;')
        self.assertEqual(report['catalogs']['rules/catalog.md']['rule_sets'], 1)
        self.assertFalse(any(name.startswith(('rules/GeoIP/', 'rules/Anywhere/')) for name in report['files']))

    def test_split_cidr_counts_each_ip_family(self):
        self.config['jobs'] = [{'id': 'ips', 'sources': [{'path': 'input.list'}],
                               'references': [{'path': 'input.list'}], 'kind': 'cidr', 'operation': 'difference',
                               'output': 'rules/ip/example.txt', 'targets': []}]
        self.config['compatibility'] = {}
        with patch('rulekit.pipeline.cidr_operate', return_value=parse('IP-CIDR,192.0.2.0/24\nIP-CIDR6,2001:db8::/32')):
            report = self.build()
        self.assertEqual(report['catalogs']['rules/catalog.md'],
                         {'rule_sets': 2, 'rules': 2, 'skipped': 0, 'removed': 0, 'removed_unknown': 2})
        self.assertIn('| [ip/example.txt](ip/example.txt) | 任务 ips | 1 | — | — |', self.catalog())
        self.assertIn('| [ip/example_ipv6.txt](ip/example_ipv6.txt) | 任务 ips | 1 | — | — |', self.catalog())

    def test_active_filtering_is_separate_from_dedup_and_unsupported_and_cache_stable(self):
        self.source.write_text(self.source.read_text() + 'DOMAIN,a.test\nDOMAIN,marker.by-sukka.test\n', encoding='utf-8')
        self.config['jobs'][0]['filter'] = {'drop_types': ['IP-CIDR'], 'remove_markers': ['bysukka']}
        self.config['conversions'] = [{'source': {'job': 'mixed'},
            'outputs': {'mihomo': 'rules/mihomo/mixed', 'sing-box': 'rules/sing-box/mixed'},
            'filter': {'remove_contains': ['b.test']}}]
        first = self.build()
        self.assertEqual(first['jobs']['mixed']['duplicates'], 1)
        self.assertEqual(first['jobs']['mixed']['removed'], 2)
        for app in ('mihomo', 'sing-box'):
            stats = first['catalogs'][f'rules/{app}/catalog.md']
            self.assertEqual((stats['rules'], stats['removed'], stats['skipped']), (2, 3, 1))
        self.assertEqual(first['catalogs']['rules/catalog.md']['removed'], 2)
        self.assertEqual(first['files'], self.build()['files'])

    def test_native_marker_cleanup_counts_values_removed_with_logical_branch(self):
        path = self.root / 'upstream/sing-box/example.json'
        path.parent.mkdir(parents=True)
        data = {'version': 2, 'rules': [
            {'type': 'logical', 'mode': 'and', 'rules': [
                {'domain': ['marker.by-sukka.test']}, {'port': [443]}]},
            {'domain': ['kept.test']} ]}
        path.write_text(json.dumps(data), encoding='utf-8')
        from rulekit.catalog import render_catalogs
        config_file = self.root / 'pipeline.json'
        config_file.write_text(json.dumps({key: value for key, value in self.config.items() if key != 'compatibility'}), encoding='utf-8')
        builder = Builder(load(config_file), self.root, offline=True)
        builder.stage = self.root / 'native-out'
        builder.native(path, 'rules/sing-box/sukka/example.json', 'sing-box', markers=['bysukka'])
        stats = builder.report['native_filter']['rules/sing-box/sukka/example.json']
        self.assertEqual(stats, {'markers_removed': 1, 'removed': 2})
        _, summaries = render_catalogs(builder.report, builder.config, builder.written)
        self.assertEqual(summaries['rules/sing-box/catalog.md']['removed'], 2)
        self.assertEqual(json.loads(path.read_text()), data)

    def test_local_snapshot_does_not_claim_zero_historical_removals(self):
        self.config['compatibility'] = {}
        self.config['conversions'] = [{'source': {'job': 'mixed'}, 'outputs': {'mihomo': 'rules/mihomo/mixed'}}]
        self.build()
        source = self.root / 'rules/mixed.list'
        source.parent.mkdir()
        source.write_text('DOMAIN,kept.test\n', encoding='utf-8')
        with output_transaction(self.root / 'local-out', self.root) as stage:
            report = Builder(load(self.root / 'pipeline.json'), self.root, offline=True).build(stage, profile='local')
        stats = report['catalogs']['rules/mihomo/catalog.md']
        self.assertEqual((stats['removed'], stats['removed_unknown']), (0, 1))


if __name__ == '__main__':
    unittest.main()

"""真实失效边界：日期噪音、依赖传播、缓存损坏、编译器变化、HTTP 304。"""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.cache import BuildCache
from rulekit.compiler import Compiler
from rulekit.config import load
from rulekit.fingerprints import stable_text
from rulekit.pipeline import Builder, output_transaction
from rulekit.sources import Sources
from rulekit.api import filter_text, render_list


class IncrementalTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'input.list'
        self.source.write_text('# UPDATED: 2026-12-01 01:02:03\nDOMAIN,a.test\nDOMAIN,b.test\n', encoding='utf-8')
        self.config = {'version': 2, 'output_root': 'out', 'cache_dir': 'cache', 'targets': ['mihomo', 'sing-box'],
                       'jobs': [{'id': 'a', 'sources': [{'path': 'input.list'}], 'output': 'rules/a.list',
                                 'filter': {'remove': ['DOMAIN,b.test']}},
                                {'id': 'b', 'sources': [{'job': 'a'}], 'output': 'rules/b.list'}]}

    def build(self, rebuild=False):
        (self.root / 'config.json').write_text(json.dumps(self.config), encoding='utf-8')
        builder = Builder(load(self.root / 'config.json'), self.root, offline=True, rebuild=rebuild)
        with redirect_stdout(io.StringIO()), output_transaction(self.root / 'out', self.root) as stage:
            report = builder.build(stage)
        return report

    def test_date_only_skips_all_processing_and_keeps_complete_bundle(self):
        first = self.build()
        self.source.write_text(self.source.read_text().replace('2026-12-01', '2026-12-02'), encoding='utf-8')
        second = self.build()
        self.assertNotEqual(first['inputs'], second['inputs'])
        self.assertEqual(first['files'], second['files'])
        self.assertEqual(second['incremental']['filter'], {'built': 0, 'reused': 2})
        self.assertEqual(second['incremental']['convert'], {'built': 0, 'reused': 4})
        self.assertEqual(set(first['jobs']), set(second['jobs']))

    def test_policy_change_with_identical_output_does_not_rebuild_dependents(self):
        first = self.build()
        self.config['jobs'][0]['filter']['remove'].append('DOMAIN,absent.test')
        second = self.build()
        self.assertEqual(first['files'], second['files'])
        self.assertEqual(second['incremental']['filter'], {'built': 1, 'reused': 1})
        self.assertEqual(second['incremental']['convert']['built'], 0)
        self.config['jobs'][0]['filter']['remove'] = []
        third = self.build()
        self.assertNotEqual(second['files'], third['files'])
        self.assertEqual(third['incremental']['filter']['reused'], 0)

    def test_rule_order_and_options_are_not_ignored(self):
        self.build()
        self.source.write_text('IP-CIDR,192.0.2.0/24,no-resolve\nDOMAIN,a.test\n', encoding='utf-8')
        first = self.build()
        self.source.write_text('DOMAIN,a.test\nIP-CIDR,192.0.2.0/24\n', encoding='utf-8')
        second = self.build()
        self.assertEqual(second['incremental']['filter']['reused'], 0)
        self.assertNotEqual(first['files'], second['files'])

    def test_corrupt_cache_recomputes_and_rebuild_bypasses_cache(self):
        first = self.build()
        for path in (self.root / 'artifacts/filter').glob('*.json'):
            path.write_text('{broken', encoding='utf-8')
        second = self.build()
        self.assertEqual(second['incremental']['filter']['built'], 2)
        self.assertEqual(first['files'], second['files'])
        third = self.build(rebuild=True)
        self.assertTrue(all(count['reused'] == 0 for count in third['incremental'].values()))
        self.assertEqual(first['files'], third['files'])

    def test_unknown_fields_and_bad_parameter_types_fail_early(self):
        for section, field, value in [('network', 'retries', 0), ('network', 'timeout', False),
                                       ('incremental', 'enabeld', True)]:
            self.config[section] = {field: value}
            with self.subTest(section=section, field=field), self.assertRaises(ValueError):
                self.build()
            del self.config[section]
        self.config['jobs'][0]['filter']['remove_types'] = ['DOMAIN']
        with self.assertRaisesRegex(ValueError, '未知字段'):
            self.build()

    def test_strict_source_text_survives_cache_and_remote_references(self):
        self.source.write_text('DOMAIN,Upper.Test,ProxyA\nDOMAIN,Upper.Test,ProxyB\nIP-CIDR,192.0.2.0/24,no-resolve\n', encoding='utf-8')
        self.config['jobs'] = [{'id': 'a', 'sources': [{'path': 'input.list'}],
                               'references': [{'url': 'https://example.invalid/remove'}], 'output': 'rules/a.list',
                               'filter': {'exact_match': 'line', 'preserve_source': True}}]
        original_fetch = Sources.fetch
        def fetch(reader, location):
            if location.startswith('https:'):
                return 'DOMAIN,Upper.Test,ProxyA\nIP-CIDR,192.0.2.0/24\n'
            return original_fetch(reader, location)
        with patch.object(Sources, 'fetch', fetch):
            first, second = self.build(), self.build()
        text = (self.root / 'out/rules/a.list').read_text()
        self.assertIn('DOMAIN,Upper.Test,ProxyB', text)
        self.assertNotIn('ProxyA', text)
        self.assertIn('no-resolve', text)
        self.assertEqual(first['files'], second['files'])
        self.assertEqual(second['incremental']['filter']['reused'], 1)

    def test_description_does_not_invalidate_effective_policy(self):
        first = self.build()
        self.config['jobs'][0]['filter']['description'] = 'documentation only'
        second = self.build()
        self.assertEqual(first['files'], second['files'])
        self.assertEqual(second['incremental']['filter']['built'], 0)

    def test_exact_line_removal_retains_case_options_strategy_and_unknown_types(self):
        source = ('DOMAIN,Upper.Test,ProxyA\nDOMAIN,Upper.Test,ProxyB\nDOMAIN,upper.test,ProxyA\n'
                  'DOMAIN, Upper.Test,ProxyA\nUSER-AGENT,Prime*\nNEW-RULE,Value,Extra')
        rules, _ = filter_text(source, {'exact_match': 'line', 'remove': ['DOMAIN,Upper.Test,ProxyA', 'NEW-RULE,Value,Extra']})
        text = render_list(rules, preserve_source=True)
        self.assertNotIn('\nDOMAIN,Upper.Test,ProxyA\n', text)
        self.assertIn('DOMAIN,Upper.Test,ProxyB', text)
        self.assertIn('DOMAIN,upper.test,ProxyA', text)
        self.assertIn('DOMAIN, Upper.Test,ProxyA', text)
        self.assertIn('USER-AGENT,Prime*', text)
        self.assertNotIn('NEW-RULE', text)

    def test_coverage_all_preserves_source_subnet_and_does_not_cut_partial_overlap(self):
        source = 'IP-CIDR,192.0.2.0/24\nIP-CIDR,198.51.100.0/24\nPROCESS-NAME,VideoApp\nURL-REGEX,^Video.*$'
        reference = 'IP-CIDR,192.0.0.0/16\nIP-CIDR,198.51.100.0/25\nPROCESS-NAME,VideoApp\nURL-REGEX,^.*$'
        rules, _ = filter_text(source, {'mode': 'covered', 'coverage_scope': 'all'}, references=reference)
        self.assertEqual([rule.render() for rule in rules], ['IP-CIDR,192.0.2.0/24', 'PROCESS-NAME,VideoApp'])

    def test_suffix_removal_has_domain_boundary_and_combines_with_exact_reference(self):
        source = 'DOMAIN,a.cn\nDOMAIN,a.cnbeta.com\nDOMAIN,cn.example.com\nDOMAIN,remove.test\nPROCESS-NAME,client.cn'
        result, _ = filter_text(source, {'remove_coverage': ['DOMAIN-SUFFIX,cn']}, references='DOMAIN,remove.test')
        self.assertEqual([rule.render() for rule in result], ['DOMAIN,a.cnbeta.com', 'DOMAIN,cn.example.com', 'PROCESS-NAME,client.cn'])

    def test_final_dedup_after_additions_rewrites_and_options(self):
        source = 'DOMAIN-SUFFIX,a.test\nDOMAIN,a.test\nDOMAIN,a.test\nIP-CIDR,192.0.2.0/24\nIP-CIDR,192.0.2.0/24,no-resolve'
        policy = {'suffix_to_domain': ['a.test'], 'add': ['DOMAIN,a.test', 'DOMAIN,new.test', 'DOMAIN,new.test']}
        result, _ = filter_text(source, policy)
        self.assertEqual([rule.render() for rule in result], ['DOMAIN,a.test', 'IP-CIDR,192.0.2.0/24',
                         'IP-CIDR,192.0.2.0/24,no-resolve', 'DOMAIN,new.test'])
        result, _ = filter_text('DOMAIN,a.test,P1\nDOMAIN,a.test,P1\nDOMAIN,a.test,P2',
                                {'exact_match': 'line', 'add': ['DOMAIN,a.test,P1']})
        self.assertEqual([rule.original for rule in result], ['DOMAIN,a.test,P1', 'DOMAIN,a.test,P2'])

    def test_coverage_merge_is_opt_in_and_preserves_distinct_options_and_policies(self):
        source = ('DOMAIN,a.example.com\nDOMAIN-SUFFIX,example.com\nDOMAIN-SUFFIX,sub.example.com\n'
                  'IP-CIDR,192.0.2.0/25\nIP-CIDR,192.0.2.0/24\nIP-CIDR,192.0.2.0/25,no-resolve\n'
                  'DOMAIN-KEYWORD,example\nDOMAIN,policy.example.com,OtherPolicy')
        unchanged, stats = filter_text(source)
        self.assertEqual(len(unchanged), 8)
        self.assertEqual(stats['merged'], 0)
        result, stats = filter_text(source, {'merge_covered': True})
        self.assertEqual([rule.original for rule in result], ['DOMAIN-SUFFIX,example.com', 'IP-CIDR,192.0.2.0/24',
                         'IP-CIDR,192.0.2.0/25,no-resolve', 'DOMAIN-KEYWORD,example', 'DOMAIN,policy.example.com,OtherPolicy'])
        self.assertEqual(stats['merged'], 3)


class CompilerCacheTest(unittest.TestCase):
    def test_verified_binary_cache_respects_compiler_flags_and_dates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = BuildCache(root / 'cache')
            binary = root / 'compiler.exe'
            binary.write_bytes(b'compiler-v1')
            source, target = root / 'source.yaml', root / 'source.mrs'
            source.write_text('# Last Updated: 2026-12-01T00:00:00Z\npayload: [a.test]\n', encoding='utf-8')
            adapter = SimpleNamespace(compile_command=lambda binary, source, target, behavior: [binary, behavior, str(source), str(target)])
            def info():
                return {'path': 'rules/source.yaml', 'behavior': 'domain', 'compiled': False}
            with patch('rulekit.compiler.subprocess.run', return_value=SimpleNamespace(stdout='v1', returncode=0)):
                compiler = Compiler({'mihomo': str(binary)}, cache, 'code-v1')
                task = compiler.prepare('mihomo', adapter, source, target, info())
                cache.put_binary(task[3], b'compiled-content')
                source.write_text(source.read_text().replace('2026-12-01', '2026-12-02'), encoding='utf-8')
                record = info()
                self.assertIsNone(compiler.prepare('mihomo', adapter, source, target, record))
                self.assertTrue(record['compiled'])
                self.assertEqual(target.read_bytes(), b'compiled-content')
                self.assertIsNotNone(compiler.prepare('mihomo', adapter, source, target, {**info(), 'behavior': 'ipcidr'}))
                binary.write_bytes(b'compiler-v2')
                changed = Compiler({'mihomo': str(binary)}, cache, 'code-v1')
                self.assertIsNotNone(changed.prepare('mihomo', adapter, source, target, info()))
                (root / 'cache/compile' / (task[3] + '.bin')).write_bytes(b'corrupt')
                self.assertIsNotNone(compiler.prepare('mihomo', adapter, source, target, info()))


class FingerprintAndHTTPTest(unittest.TestCase):
    def test_only_known_whole_comment_timestamps_are_ignored(self):
        old = b'# Last Updated: 2026-12-01T01:02:03.000Z\nDOMAIN,a.test\n'
        self.assertEqual(stable_text(old), stable_text(old.replace(b'12-01', b'12-02')))
        for text in [b'URL-REGEX,^2026-12-01$', b'# License: Copyright 2026-12-01',
                     b'# Source: https://example.test (last updated: 2026-12-01)']:
            self.assertNotEqual(stable_text(text), stable_text(text.replace(b'12-01', b'12-02')))

    def test_conditional_304_uses_verified_content_and_refreshes_check_time(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            url = 'https://example.invalid/rules'
            reader = Sources(root, root / 'cache', {'cache_ttl_seconds': 0})
            response = io.BytesIO(b'DOMAIN,a.test\n')
            response.headers = {'Content-Type': 'text/plain', 'ETag': 'v1', 'Last-Modified': 'Tue, 01 Dec 2026 00:00:00 GMT'}
            with patch('rulekit.sources.urlopen', return_value=response):
                self.assertEqual(reader.fetch(url), 'DOMAIN,a.test\n')
            with patch('rulekit.sources.urlopen', side_effect=HTTPError(url, 304, 'Not Modified', {}, None)) as request:
                self.assertEqual(reader.fetch(url), 'DOMAIN,a.test\n')
                self.assertEqual(request.call_args.args[0].get_header('If-none-match'), 'v1')
            path = root / 'cache' / (hashlib.sha256(url.encode()).hexdigest() + '.txt')
            path.write_text('corrupt', encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, '离线缓存缺失'):
                Sources(root, root / 'cache', offline=True).fetch(url)


if __name__ == '__main__':
    unittest.main()

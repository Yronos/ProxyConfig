"""离线回归：匹配语义、依赖顺序、缓存、事务和转换结果。"""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.config import load, plan, producer
from rulekit.convert import load_adapter
from rulekit.filter import apply, Coverage, SuffixIndex, regional
from rulekit.model import parse
from rulekit.pipeline import Builder, output_transaction
from rulekit.sources import Sources, safe_path


class RulesTest(unittest.TestCase):
    def test_formats_regex_and_case(self):
        self.assertEqual(parse('\ufeff.example.com\n+.EXAMPLE.org\nexact.test', 'domainset'),
                         parse('DOMAIN-SUFFIX,example.com\nDOMAIN-SUFFIX,example.org\nDOMAIN,exact.test'))
        rules = parse('HOST,EXAMPLE.COM,Proxy\nDOMAIN-REGEX,^Foo[0-9]{1,3}$\nPROCESS-PATH,/Applications/Foo\nIP-CIDR,10.0.0.1/24,no-resolve')
        self.assertEqual(rules[0].value, 'example.com')
        self.assertEqual(rules[1].value, '^Foo[0-9]{1,3}$')
        self.assertEqual(rules[2].value, '/Applications/Foo')
        self.assertEqual(rules[3].render(), 'IP-CIDR,10.0.0.0/24,no-resolve')
        self.assertEqual(parse('192.0.2.1', 'auto')[0].render(), 'IP-CIDR,192.0.2.1/32')
        logical = 'AND,((DOMAIN,a.com),(NETWORK,tcp))'
        self.assertEqual(parse(logical)[0].render(), logical)
        for text in ['not a rule', 'IP-CIDR,bad-network']:
            with self.assertRaises(ValueError):
                parse(text)

    def test_suffix_boundary_and_direction(self):
        index = SuffixIndex(['example.com'])
        self.assertTrue(index.covers('a.example.com'))
        self.assertTrue(index.covers('example.com'))
        self.assertFalse(index.covers('badexample.com'))
        self.assertFalse(index.covers('com'))
        self.assertFalse(Coverage(parse('DOMAIN,example.com')).covers(parse('DOMAIN-SUFFIX,example.com')[0]))

    def test_exact_and_coverage(self):
        source = parse('DOMAIN,A.com\nDOMAIN,a.com\nDOMAIN,b.com\nDOMAIN-SUFFIX,foo.example.com')
        refs = parse('DOMAIN,a.com\nDOMAIN-SUFFIX,example.com')
        out, stats = apply(source, {'add_rules': parse('DOMAIN,a.com'), 'add_overrides_exclude': False}, refs)
        self.assertEqual([r.value for r in out], ['b.com', 'foo.example.com'])
        self.assertEqual(stats['duplicates'], 1)
        for mode, expected in [('covered',['a.com','foo.example.com']),('uncovered',['b.com'])]:
            out, _ = apply(source, {'mode': mode}, refs)
            self.assertEqual([r.value for r in out], expected)

    def test_suffix_and_rewrite(self):
        out, _ = apply(parse('.a.com\n.b.cn\n.c.co.uk', 'domainset'), {'mode': 'suffix_allow', 'suffixes': ['cn', 'co.uk']})
        self.assertEqual([r.value for r in out], ['b.cn', 'c.co.uk'])
        out, _ = apply(parse('DOMAIN-SUFFIX,api.example.com'), {'suffix_to_domain': ['api.example.com']})
        self.assertEqual(out[0].kind, 'DOMAIN')
        out, _ = apply(parse('DOMAIN,th1s_rule5et.example\nDOMAIN,keep.example'), {'remove_markers':['th1s-rule5et']})
        self.assertEqual([r.value for r in out], ['keep.example'])

    def test_regional_threshold_counts_distinct_domains(self):
        policy = {'regional_tlds': ['cn', 'jp', 'uk'], 'second_level_indicators': ['co'],
                  'special_purpose_cctlds': ['io'], 'generic_tlds': ['com'], 'threshold': 2}
        self.assertEqual(len(regional(parse('DOMAIN,x.cn\nDOMAIN,x.cn\nDOMAIN,x.com'), policy)), 3)
        out = regional(parse('DOMAIN,x.cn\nDOMAIN,x.co.uk\nDOMAIN,x.com\nDOMAIN,x.io'), policy)
        self.assertEqual([r.value for r in out], ['x.com', 'x.io'])

    def test_mihomo_mixed_and_options(self):
        outputs, skipped = load_adapter('mihomo').convert(parse('DOMAIN,example.com\nIP-CIDR,10.0.0.0/8,no-resolve\nDOMAIN-KEYWORD,foo\nUSER-AGENT,bar'))
        self.assertEqual(outputs[0]['behavior'], 'classical')
        self.assertFalse(outputs[0]['compile'])
        self.assertIn('no-resolve', outputs[0]['content'])
        self.assertEqual([o['behavior'] for o in outputs[1:]], ['domain', 'ipcidr'])
        self.assertTrue(all(o['subset'] for o in outputs[1:]))
        self.assertEqual(skipped, ['USER-AGENT,bar'])

    def test_singbox_or_and_empty(self):
        adapter = load_adapter('sing-box')
        outputs, skipped = adapter.convert(parse('DOMAIN,a.com\nPROCESS-NAME,Foo\nDST-PORT,100-200\nURL-REGEX,^foo'))
        self.assertEqual(json.loads(outputs[0]['content'])['rules'], [{'domain':['a.com']}, {'process_name':['Foo']}, {'port_range':['100:200']}])
        self.assertEqual(skipped, ['URL-REGEX,^foo'])
        empty, _ = adapter.convert([])
        self.assertEqual(json.loads(empty[0]['content'])['rules'], [])
        self.assertFalse(empty[0]['compile'])


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / 'input.list').write_text('DOMAIN,a.com\nDOMAIN,b.com\n', encoding='utf-8')
        self.config = {'version':2, 'jobs':[
            {'id':'b','sources':[{'path':'input.list'}], 'references':[{'path':'rules/a.list'}], 'output':'rules/b.list'},
            {'id':'a','sources':[{'path':'input.list'}], 'output':'rules/a.list', 'filter':{'remove':['DOMAIN,b.com']}}
        ], 'output_root':'out','cache_dir':'cache','targets':['mihomo','sing-box']}

    def tearDown(self):
        self.tmp.cleanup()

    def config_load(self):
        path = self.root / 'config.json'
        path.write_text(json.dumps(self.config), encoding='utf-8')
        return load(path)

    def test_dependency_freshness_and_determinism(self):
        config = self.config_load()
        self.assertEqual(plan(config, ['b']), ['a', 'b'])
        (self.root / 'rules').mkdir()
        (self.root / 'rules/a.list').write_text('DOMAIN,b.com', encoding='utf-8')
        destination, snapshots = self.root / 'out', []
        for _ in range(2):
            with output_transaction(destination, self.root) as stage, redirect_stdout(io.StringIO()):
                Builder(config, self.root).build(stage, selected=['b'])
            # 每轮审计报告包含缓存命中统计；规则与 provider 产物必须逐字节稳定。
            snapshots.append({p.relative_to(destination):p.read_bytes() for p in destination.rglob('*')
                              if p.is_file() and p.name != 'build-report.json'})
        self.assertEqual(snapshots[0], snapshots[1])
        self.assertIn('DOMAIN,b.com', (destination / 'rules/b.list').read_text())
        self.assertEqual((self.root / 'rules/a.list').read_text(), 'DOMAIN,b.com')

    def test_cycle_and_duplicate_outputs(self):
        self.config['jobs'][1]['sources'] = [{'job':'b'}]
        with self.assertRaisesRegex(ValueError, '循环'):
            plan(self.config_load())
        self.config['jobs'][1]['output'] = 'rules/b.list'
        with self.assertRaisesRegex(ValueError, '同一文件'):
            self.config_load()

    def test_transaction_and_paths(self):
        destination = self.root / 'out'
        with output_transaction(destination, self.root) as stage:
            (stage / 'good').write_text('valid')
        with self.assertRaises(RuntimeError):
            with output_transaction(destination, self.root) as stage:
                (stage / 'partial').write_text('bad')
                raise RuntimeError('failed')
        self.assertEqual((destination / 'good').read_text(), 'valid')
        self.assertFalse((destination / 'partial').exists())
        for unsafe in [self.root / 'rules', self.root]:
            with self.assertRaises(ValueError):
                with output_transaction(unsafe, self.root):
                    pass
        with self.assertRaises(ValueError):
            safe_path(self.root, '../escape')

    def test_prefetch_once_and_offline(self):
        reader = Sources(self.root, self.root / 'cache')
        with patch.object(reader, 'fetch', return_value='DOMAIN,a.com') as fetch:
            reader.prefetch(['https://example.invalid/a'] * 4)
            reader.read('https://example.invalid/a')
            self.assertEqual(fetch.call_count, 1)
        with self.assertRaisesRegex(RuntimeError, '离线缓存缺失'):
            Sources(self.root, self.root / 'empty', offline=True).fetch('https://example.invalid/missing')

    def test_strict_conversion_and_compiler_failure(self):
        self.config['unsupported'] = 'error'
        (self.root / 'input.list').write_text('USER-AGENT,Foo')
        with self.assertRaisesRegex(ValueError, '无法转换'):
            with output_transaction(self.root / 'out', self.root) as stage, redirect_stdout(io.StringIO()):
                Builder(self.config_load(), self.root).build(stage, selected=['a'])
        self.assertFalse((self.root / 'out').exists())
        with self.assertRaisesRegex(RuntimeError, '编译失败'):
            Builder.compile_one(([sys.executable, '-c', 'raise SystemExit(7)'], self.root/'bad.srs', {'path':'bad.json'}))

    def test_repository_plan_includes_enabled_jobs_and_their_dependencies_once(self):
        config = load(GENERAL / 'config/pipeline.yaml')
        jobs = config['jobs']
        required = {name for name, job in jobs.items() if job.get('enabled', True)}
        seen = set()
        for name in plan(config):
            self.assertNotIn(name, seen)
            job = jobs[name]
            for source in job['sources'] + job.get('references', []):
                dependency = producer(source, config)
                if dependency:
                    self.assertIn(dependency, seen, f'{name} 必须在 {dependency} 之后执行')
                    required.add(dependency)
            seen.add(name)
        self.assertEqual(seen, required)


if __name__ == '__main__':
    unittest.main()

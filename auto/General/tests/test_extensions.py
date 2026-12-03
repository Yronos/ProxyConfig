"""独立配置与类型过滤回归；临时目录模拟新增应用，不编辑仓库配置。"""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.cli import main
from rulekit.config import load, plan
from rulekit.filter import apply
from rulekit.filter.types import drop_rule_types, normalize_types
from rulekit.model import parse
from rulekit.pipeline import Builder, output_transaction


class TypeFilterTest(unittest.TestCase):
    def test_batch_all_requested_and_future_types(self):
        text = '\n'.join([
            'DOMAIN,a.test', 'DOMAIN-SUFFIX,b.test', 'DOMAIN-KEYWORD,word',
            'DOMAIN-WILDCARD,*.test', 'IP-CIDR,192.0.2.0/24', 'IP-CIDR6,2001:db8::/32',
            'IP-ASN,64512', 'GEOIP,CN', 'USER-AGENT,Agent', 'URL-REGEX,^https://',
            'PROCESS-NAME,App', 'NEW-RULE,value', 'NETWORK,tcp'])
        rules = parse(text)
        output, counts = drop_rule_types(rules, [r.kind.lower() for r in rules[:-1]])
        self.assertEqual(output, rules[-1:])
        self.assertEqual(sum(counts.values()), 12)
        self.assertEqual(drop_rule_types(rules, ['*'])[0], [])

    def test_aliases_case_and_invalid_lists(self):
        self.assertEqual(normalize_types([' host ', 'ip6-cidr', 'DOMAIN']),
                         frozenset({'DOMAIN', 'IP-CIDR6'}))
        for value in ['DOMAIN', None, [12], ['DOMAIN-*'], [''], ['IP_CIDR']]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize_types(value)

    def test_no_type_leak_from_additions_or_rewrite(self):
        source = parse('DOMAIN,a.test\nDOMAIN-SUFFIX,b.test\nNETWORK,tcp')
        for override in [True, False]:
            output, stats = apply(source, {
                'drop_types':['DOMAIN'], 'suffix_to_domain':['b.test'],
                'add':['HOST,manual.test', 'NETWORK,udp'], 'add_overrides_exclude':override})
            self.assertEqual([r.render() for r in output], ['NETWORK,tcp', 'NETWORK,udp'])
            self.assertEqual(stats['type_removed'], {'DOMAIN':2})
            self.assertEqual(stats['add_type_removed'], {'DOMAIN':1})
        self.assertEqual(apply(source, {'drop_types':['*'], 'add':['DOMAIN,manual.test']})[0], [])


class RecipeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / 'recipes').mkdir()
        (self.root / 'convert').mkdir()
        (self.root / 'input.list').write_text('DOMAIN,keep.test\nDOMAIN,remove.test\nIP-CIDR,192.0.2.0/24\n', encoding='utf-8')
        self.config = {'version':2, 'output_root':'out', 'cache_dir':'cache',
                       'targets':['sing-box'], 'recipe_dirs':['recipes'], 'conversion_dirs':['convert']}

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, relative, value):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding='utf-8')
        return path

    def config_load(self):
        return load(self.write('pipeline.json', self.config))

    def add_recipe(self, ident='example', **extra):
        self.write(f'recipes/{ident}/job.json', {'id':ident, 'sources':[{'path':'input.list'}],
                   'output':f'rules/{ident}.list', **extra})
        self.write(f'recipes/{ident}/convert.json', {'outputs':{'sing-box':f'rules/sing-box/{ident}'}})

    def build(self, config=None, profile='full'):
        builder = Builder(config or self.config_load(), self.root, offline=True)
        with output_transaction(self.root / 'out', self.root) as stage, redirect_stdout(io.StringIO()):
            report = builder.build(stage, profile=profile)
        return report

    def test_split_files_and_automatic_discovery(self):
        self.add_recipe()
        self.write('recipes/example/filter.json', {'sort':True})
        self.write('recipes/example/remove.json', {'types':['IP-CIDR'], 'rules':['DOMAIN,remove.test']})
        self.write('recipes/example/add.json', {'rules':['DOMAIN,manual.test', 'IP-CIDR,198.51.100.0/24']})
        config = self.config_load()
        original = (self.root / 'pipeline.json').read_bytes()
        report = self.build(config)
        result = json.loads((self.root / 'out/rules/sing-box/example.json').read_text())
        self.assertEqual(result['rules'], [{'domain':['keep.test', 'manual.test']}])
        self.assertEqual(report['jobs']['example']['add_type_removed'], {'IP-CIDR':1})
        self.add_recipe('another-app')
        updated = load(self.root / 'pipeline.json')
        self.assertEqual(set(plan(updated)), {'example', 'another-app'})
        self.assertEqual((self.root / 'pipeline.json').read_bytes(), original)
        self.build(updated)
        self.assertTrue((self.root / 'out/rules/sing-box/another-app.json').exists())

    def test_new_and_disabled_recipe_conversion_scope(self):
        self.add_recipe()
        self.add_recipe('disabled', enabled=False)
        report = self.build(profile='local')
        self.assertEqual(report['files'], {})  # 新规则没有旧文件，local 默认不读。
        report = self.build()
        self.assertEqual(report['order'], ['example'])
        self.assertNotIn('rules/sing-box/disabled.json', report['files'])

    def test_standalone_conversion_filter(self):
        self.write('convert/only.json', {'source':{'path':'input.list'},
                   'outputs':{'sing-box':'rules/sing-box/only'},
                   'filter':{'drop_types':['IP-CIDR', 'IP-ASN'], 'remove':['DOMAIN,remove.test'],
                             'add':['DOMAIN,manual.test', 'IP-ASN,64512']}})
        report = self.build(profile='local')
        result = json.loads((self.root / 'out/rules/sing-box/only.json').read_text())
        self.assertEqual(result['rules'], [{'domain':['keep.test', 'manual.test']}])
        self.assertNotIn('type_filter', report)

    def test_remove_types_in_cidr_post_filter(self):
        self.add_recipe(kind='cidr', operation='difference', references=[{'path':'input.list'}], output='rules/example.txt')
        self.write('recipes/example/remove.json', {'types':['IP-CIDR6'], 'rules':['IP-CIDR,192.0.2.0/24']})
        self.write('recipes/example/add.json', {'rules':['IP-CIDR,198.51.100.0/24', 'IP-CIDR6,2001:db8:1::/48']})
        fake = SimpleNamespace(returncode=0, stdout=json.dumps(['192.0.2.0/24', '2001:db8::/32']), stderr='')
        with patch('rulekit.pipeline.shutil.which', return_value='node'), patch('rulekit.pipeline.subprocess.run', return_value=fake):
            report = self.build()
            self.assertEqual((self.root / 'out/rules/example.txt').read_text().strip(), '198.51.100.0/24')
            self.assertEqual((self.root / 'out/rules/example_ipv6.txt').read_text().strip(), '')
            self.assertEqual(report['jobs']['example']['post_filter']['add_type_removed'], {'IP-CIDR6':1})
            self.write('recipes/example/remove.json', {'types':['IP-CIDR', 'IP-CIDR6']})
            report = self.build()
            self.assertEqual(report['jobs']['example']['post_filter']['type_removed'], {'IP-CIDR':1, 'IP-CIDR6':1})
            self.assertEqual(report['jobs']['example']['types'], {})
            self.assertEqual((self.root / 'out/rules/example.txt').read_text().strip(), '')

    def test_remove_types_only_affects_own_recipe(self):
        source = ('DOMAIN,keep.test\nUSER-AGENT,InstantVideo.US*\n'
                  'USER-AGENT,Prime%20Video*\nUSER-AGENT,NewAgent*\nPROCESS-NAME,PrimeVideo\n')
        (self.root/'input.list').write_text(source, encoding='utf-8')
        self.add_recipe('amazon')
        self.add_recipe('unrelated')
        self.write('recipes/amazon/remove.json', {'types':['user-agent'], 'rules':['PROCESS-NAME,PrimeVideo']})
        self.write('recipes/amazon/add.json', {'rules':['USER-AGENT,AddedAgent*'], 'overrides_exclude':True})
        report = self.build()
        filtered = parse((self.root/'out/rules/amazon.list').read_text(encoding='utf-8'))
        unaffected = parse((self.root/'out/rules/unrelated.list').read_text(encoding='utf-8'))
        self.assertEqual(filtered, parse('DOMAIN,keep.test'))
        self.assertEqual(unaffected, parse(source))
        self.assertEqual(report['jobs']['amazon']['type_removed'], {'USER-AGENT':3})
        self.assertEqual(report['jobs']['amazon']['add_type_removed'], {'USER-AGENT':1})
        self.assertEqual(report['jobs']['unrelated']['type_removed'], {})
        self.assertEqual((self.root/'input.list').read_text(encoding='utf-8'), source)

    def test_remove_all_types_is_local_to_recipe(self):
        self.add_recipe('empty')
        self.add_recipe('unrelated')
        self.write('recipes/empty/remove.json', {'types':['*']})
        report = self.build()
        self.assertEqual(report['jobs']['empty']['output'], 0)
        self.assertEqual(report['jobs']['unrelated']['output'], 3)
        result = json.loads((self.root/'out/rules/sing-box/empty.json').read_text())
        self.assertEqual(result['rules'], [])

    def test_configuration_errors(self):
        self.add_recipe()
        self.write('recipes/example/remove.json', {'types':'USER-AGENT'})
        with self.assertRaisesRegex(ValueError, '字符串数组'):
            self.config_load()
        self.write('recipes/example/remove.json', {'types':['USER-AGENT']})
        self.write('recipes/example/filter.json', {'drop_types':['DOMAIN']})
        with self.assertRaisesRegex(ValueError, 'remove.json 的 types'):
            self.config_load()
        self.write('recipes/example/filter.json', {'remove':['DOMAIN,a.test']})
        with self.assertRaisesRegex(ValueError, 'add.json / remove.json'):
            self.config_load()
        self.write('recipes/example/filter.json', {'sort':True})
        self.add_recipe(filter={'sort':False})
        with self.assertRaisesRegex(ValueError, '重复定义'):
            self.config_load()
        self.add_recipe()
        self.write('convert/duplicate.json', {'source':{'path':'input.list'}, 'outputs':{'sing-box':'rules/sing-box/example'}})
        with self.assertRaisesRegex(ValueError, '转换输出重复'):
            self.config_load()
        self.config['recipe_dirs'] = ['missing']
        with self.assertRaisesRegex(ValueError, '目录不存在'):
            self.config_load()

    def test_cli_has_no_global_type_filter(self):
        self.add_recipe()
        self.write('recipes/example/remove.json', {'types':['USER-AGENT']})
        self.config_load()
        args = ['--config', str(self.root/'pipeline.json'), '--root', str(self.root), '--plan']
        stream = io.StringIO()
        with redirect_stdout(stream):
            self.assertEqual(main(args), 0)
        self.assertNotIn('drop_types', json.loads(stream.getvalue()))
        for flag in ['--drop-types', '--type-filter']:
            with self.subTest(flag=flag), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(args + [flag, 'USER-AGENT'])
        for key in ['type_filter_file', 'type_filter']:
            self.config[key] = {}
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, '对应配方的 remove.json'):
                self.config_load()
            self.config.pop(key)


if __name__ == '__main__':
    unittest.main()

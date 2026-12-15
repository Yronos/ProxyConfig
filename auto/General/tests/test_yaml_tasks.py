"""单文件任务的用户行为：空段、同源过滤转换、依赖、校验与缓存。"""
from contextlib import redirect_stdout
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import yaml

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.config import load, plan
from rulekit.config_io import read_config
from rulekit.pipeline import Builder, output_transaction
from rulekit.schema import FIELDS
from tools.check_independence import local_input_paths


class YamlTaskTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'tasks').mkdir()
        (self.root / 'input.list').write_text('DOMAIN,a.example.com\nDOMAIN,b.cn\nUSER-AGENT,Video*\n', encoding='utf-8')
        self.pipeline = {'version': 3, 'task_dirs': ['tasks'], 'output_root': 'out',
                         'cache_dir': 'cache/sources', 'targets': ['sing-box']}
        self.write('pipeline.yaml', self.pipeline)
        self.task = {'id': 'example', 'sources': [{'path': 'input.list'}],
                     'remove': {'types': ['USER-AGENT'], 'coverage': ['DOMAIN-SUFFIX,cn']},
                     'add': {'rules': ['DOMAIN,manual.test', 'USER-AGENT,Added*']},
                     'convert': {'outputs': {'sing-box': 'rules/sing-box/example'}, 'local': True}}

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding='utf-8')
        return path

    def config(self):
        self.write('tasks/example.yaml', self.task)
        return load(self.root / 'pipeline.yaml')

    def build(self, profile='full', selected=None):
        with redirect_stdout(io.StringIO()), output_transaction(self.root / 'out', self.root) as stage:
            return Builder(self.config(), self.root, offline=True).build(stage, profile=profile, selected=selected)

    def test_convert_only_supports_same_operations_without_intermediate_file(self):
        for profile in ('full', 'local'):
            with self.subTest(profile=profile):
                result = self.build(profile)
                self.assertEqual(set(result['files']), {'rules/sing-box/example.json',
                                                        'rules/catalog.md', 'rules/sing-box/catalog.md'})
                output = json.loads((self.root / 'out/rules/sing-box/example.json').read_text())
                self.assertEqual(output['rules'], [{'domain': ['a.example.com', 'manual.test']}])
                self.assertEqual(result['jobs']['example']['add_type_removed'], {'USER-AGENT': 1})

    def test_blank_sections_and_fields_equal_omission_but_false_is_preserved(self):
        minimal = {'id': 'example', 'sources': [{'path': 'input.list'}], 'output': 'rules/example.list'}
        self.task = minimal
        expected = self.build()['files']
        for empty in (None, '', {}):
            self.task = {**minimal, **{key: empty for key in ('filter', 'remove', 'add', 'convert', 'cidr', 'regional')}}
            self.assertEqual(self.build()['files'], expected)
        self.task = {**minimal, 'filter': {key: None for key in FIELDS['task_filter']},
                     'remove': {key: None for key in FIELDS['remove']},
                     'add': {'rules': None, 'overrides_exclude': False},
                     'convert': {'outputs': {'mihomo': None, 'sing-box': ''}, 'local': False,
                                 'filter': {'sort': None, 'preset': ''}},
                     'cidr': {'operation': None, 'split_ipv6': None}, 'regional': {'preset': None}}
        self.task['sources'][0].update(url=None, job='', format=None, allow_empty=False)
        config = self.config()
        self.assertIs(config['jobs']['example']['filter']['add_overrides_exclude'], False)
        self.assertEqual(self.build()['files'], expected)

    def test_strict_original_line_and_post_filter_conversion(self):
        (self.root / 'input.list').write_text('DOMAIN,A.test,P1\nDOMAIN,A.test,P2\nDOMAIN,A.test,P1\n', encoding='utf-8')
        self.task.update(output='rules/example.list', filter={'exact_match': 'line', 'preserve_source': True},
                         remove={'rules': ['DOMAIN,A.test,P1']}, add=None)
        self.build()
        text = (self.root / 'out/rules/example.list').read_text()
        self.assertIn('DOMAIN,A.test,P2', text)
        self.assertNotIn('P1', text)

    def test_references_and_coverage_keep_source_lines(self):
        (self.root / 'references.list').write_text('DOMAIN-SUFFIX,com\n', encoding='utf-8')
        self.task.update(references=[{'path': 'references.list', 'url': None}],
                         filter={'mode': 'covered'}, remove=None, add=None)
        self.build()
        output = json.loads((self.root / 'out/rules/sing-box/example.json').read_text())
        self.assertEqual(output['rules'], [{'domain': ['a.example.com']}])

    def test_dependency_can_reference_outputless_task_and_disabled_task_is_not_published(self):
        self.write('tasks/dependent.yml', {'id': 'dependent', 'sources': [{'job': 'example'}],
                                          'output': 'rules/dependent.list'})
        self.write('tasks/off.yaml', {'id': 'off', 'enabled': False, 'sources': [{'path': 'missing.list'}],
                                     'convert': {'outputs': {'sing-box': 'rules/sing-box/off'}, 'local': True}})
        result = self.build(selected=['dependent'])
        self.assertEqual(result['order'], ['example', 'dependent'])
        self.assertIn('DOMAIN,manual.test', (self.root / 'out/rules/dependent.list').read_text())
        self.assertNotIn('rules/sing-box/off.json', self.build('local')['files'])

    def test_local_with_output_uses_existing_snapshot(self):
        self.task['output'] = 'rules/example.list'
        (self.root / 'rules').mkdir()
        (self.root / 'rules/example.list').write_text('DOMAIN,snapshot.test', encoding='utf-8')
        self.build('local')
        output = json.loads((self.root / 'out/rules/sing-box/example.json').read_text())
        self.assertEqual(output['rules'], [{'domain': ['snapshot.test']}])
        self.assertNotIn('rules/example.list', self.build('local')['files'])

    def test_independent_local_inputs_skip_disabled_jobs_and_use_dependency_snapshots(self):
        self.write('tasks/base.yaml', {'id': 'base', 'enabled': False,
                                      'sources': [{'path': 'full-only.list'}], 'output': 'base.list'})
        self.write('tasks/off.yaml', {'id': 'off', 'enabled': False, 'sources': [{'path': 'missing.list'}],
                                     'convert': {'local': True, 'outputs': {'sing-box': 'rules/sing-box/off'}}})
        self.task.update(sources=[{'job': 'base'}], references=[{'path': 'input.list'}])
        self.assertEqual(local_input_paths(self.config()), {'base.list', 'input.list'})
        self.task['output'] = 'snapshot.list'
        self.assertEqual(local_input_paths(self.config()), {'snapshot.list'})
        self.task['enabled'] = False
        self.assertEqual(local_input_paths(self.config()), set())

    def test_comments_and_blank_fields_do_not_invalidate_computation(self):
        first = self.build()
        self.task['description'] = '只改说明'
        self.task['filter'] = {'sort': None}
        second = self.build()
        self.assertEqual(first['files'], second['files'])
        self.assertEqual(second['incremental']['filter'], {'built': 0, 'reused': 1})

    def test_unknown_empty_fields_bad_types_and_missing_required_still_fail(self):
        original = copy.deepcopy(self.task)
        invalid = [{'filtter': None}, {'filter': {'srot': None}}, {'remove': {'types': 'USER-AGENT'}},
                   {'filter': {'sort': 'false'}}, {'sources': []}, {'id': None},
                   {'sources': [{'path': 'input.list', 'url': 'https://example.invalid'}]},
                   {'cidr': {'split_ipv6': True}}, {'convert': {'local': True}},
                   {'convert': {'outputs': {'wrong': None}}},
                   {'convert': {'filter': {'srot': None}}}]
        for extra in invalid:
            self.task = {**original, **extra}
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.config()

    def test_empty_task_reports_file_and_missing_field(self):
        path = self.root / 'tasks/empty.yml'
        path.write_text('# no task yet\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, r'empty\.yml\.id: 必填'):
            self.config()

    def test_duplicate_ids_output_collision_and_cycle_are_rejected(self):
        self.write('tasks/other.yml', self.task)
        with self.assertRaisesRegex(ValueError, 'ID 重复'):
            self.config()
        self.write('tasks/other.yml', {**self.task, 'id': 'other'})
        with self.assertRaisesRegex(ValueError, '转换输出重复'):
            self.config()
        self.write('tasks/other.yml', {'id': 'other', 'sources': [{'job': 'example'}]})
        self.task['sources'] = [{'job': 'other'}]
        with self.assertRaisesRegex(ValueError, '循环依赖'):
            plan(self.config())

    def test_yaml_duplicate_keys_tags_and_scalar_rules(self):
        path = self.root / 'data.yaml'
        for text in ('id: first\nid: second\n', '!!python/object/apply:os.system [echo test]', 'a: &a {b: *a}'):
            path.write_text(text, encoding='utf-8')
            with self.subTest(text=text), self.assertRaises(ValueError):
                read_config(path)
        path.write_text("words: [on, off, yes, no, 2026-12-04]\nflag: false\nregex: '^a\\.test#frag$'\n", encoding='utf-8')
        value = read_config(path)
        self.assertEqual(value['words'], ['on', 'off', 'yes', 'no', '2026-12-04'])
        self.assertIs(value['flag'], False)
        self.assertEqual(value['regex'], r'^a\.test#frag$')

    def test_template_shows_all_task_sections(self):
        template = read_config(GENERAL / 'examples/task-template.yaml')
        self.assertEqual(set(FIELDS['task']) - set(template), set())

    def assert_task_inventory(self, pipeline):
        config = load(pipeline)
        raw = read_config(pipeline)
        # 独立枚举配置源，避免和加载器一起漏掉子目录、扩展名或内联任务。
        files = {path for directory in raw.get('task_dirs', [])
                 for path in (pipeline.parent / directory).resolve().rglob('*')
                 if path.is_file() and path.suffix in {'.yaml', '.yml'}}
        expected = [read_config(path)['id'] for path in sorted(files)]
        expected.extend(task['id'] for task in raw.get('tasks', []))
        self.assertTrue(expected, f'{pipeline} 未发现任何任务')
        self.assertCountEqual(config['jobs'], expected)
        return config

    def test_repository_loads_every_declared_task_once(self):
        self.assert_task_inventory(GENERAL / 'config/pipeline.yaml')

    def test_inventory_tracks_nested_files_inline_tasks_and_changes(self):
        base = {'id': 'base', 'enabled': False, 'sources': [{'path': 'input.list'}]}
        pipeline = self.write('pipeline.yaml', {
            **self.pipeline, 'task_dirs': ['tasks', 'tasks/sub', 'extra'],
            'tasks': [{'id': 'inline', 'sources': [{'job': 'base'}]}],
        })
        self.write('tasks/sub/nested.yml', base)
        self.write('extra/other.yaml', {**base, 'id': 'off'})
        self.write('tasks/ignore.json', base)
        config = self.assert_task_inventory(pipeline)
        self.assertEqual(set(config['jobs']), {'base', 'inline', 'off'})
        self.assertEqual(plan(config), ['base', 'inline'])
        self.assertEqual(plan(config, ['off']), ['off'])

        added = self.write('tasks/new.yaml', {'id': 'new', 'sources': [{'path': 'input.list'}]})
        self.assertIn('new', self.assert_task_inventory(pipeline)['jobs'])
        self.write('tasks/new.yaml', {**base, 'id': 'renamed'})
        self.assertEqual(set(self.assert_task_inventory(pipeline)['jobs']), {'base', 'inline', 'off', 'renamed'})
        added.unlink()
        self.assertNotIn('renamed', self.assert_task_inventory(pipeline)['jobs'])


if __name__ == '__main__':
    unittest.main()

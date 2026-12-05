"""正式发布边界：类型语义、原生标记清理、摘要/源提交和文件所有权。"""
from contextlib import redirect_stdout
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import yaml

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
sys.path.insert(0, str(GENERAL / 'tools'))
from rulekit.config import load
from rulekit.convert import load_adapter
from rulekit.convert.compatibility import preserve_provider
from rulekit.filter.native import clean_markers
from rulekit.model import parse
from publish_rules import publication_plan, publish, apply_files, git, MANIFEST


class ConversionTest(unittest.TestCase):
    def test_question_mark_matches_exactly_one_label_character(self):
        output, skipped = load_adapter('sing-box').convert(parse('DOMAIN-WILDCARD,qhimgs?.com'))
        self.assertEqual(skipped, [])
        expression = json.loads(output[0]['content'])['rules'][0]['domain_regex'][0]
        for domain in ['qhimgs1.com', 'QHIMGSx.COM']:
            self.assertIsNotNone(re.search(expression, domain))
        for domain in ['qhimgs.com', 'qhimgs11.com', 'xqhimgs1.com', 'qhimgs1.com.evil', 'qhimgs..com']:
            self.assertIsNone(re.search(expression, domain))

    def test_legacy_subset_has_explicit_complete_provider(self):
        output, _ = load_adapter('mihomo').convert(parse('DOMAIN,a.test\nDOMAIN-KEYWORD,example'))
        compatible = preserve_provider(output, 'domain')
        by_suffix = {item['suffix']: item for item in compatible}
        self.assertIn('DOMAIN-KEYWORD,example', by_suffix['.full.yaml']['content'])
        self.assertEqual(by_suffix['.yaml']['behavior'], 'domain')
        self.assertTrue(by_suffix['.yaml']['subset'])
        self.assertEqual(by_suffix['.yaml']['complete_suffix'], '.full.yaml')
        self.assertEqual(output[0]['suffix'], '.yaml')

    def test_marker_only_legacy_does_not_create_fake_domain(self):
        output, _ = load_adapter('mihomo').convert(parse('IP-CIDR,192.0.2.0/24'))
        compatible = preserve_provider(output, 'domain')
        self.assertEqual(len(compatible), 1)
        self.assertEqual(compatible[0]['behavior'], 'ipcidr')
        self.assertEqual(compatible[0]['previous_behavior'], 'domain')

    def test_old_marker_domain_provider_uses_real_ip_subset(self):
        output, _ = load_adapter('mihomo').convert(parse('IP-CIDR,192.0.2.0/24,no-resolve'))
        compatible = preserve_provider(output, 'domain')
        main = next(a for a in compatible if a['suffix'] == '.yaml')
        full = next(a for a in compatible if a['suffix'] == '.full.yaml')
        self.assertEqual(main['behavior'], 'ipcidr')
        self.assertEqual(main['previous_behavior'], 'domain')
        self.assertTrue(main['compile'])
        self.assertIn('no-resolve', full['content'])

    def test_native_removal_never_creates_match_all(self):
        data = {'version': 2, 'rules': [{'domain': ['marker.example']},
            {'domain': ['marker.example'], 'ip_cidr': ['192.0.2.0/24']},
            {'domain': ['marker.example', 'keep.test']}]}
        original = deepcopy(data)
        cleaned, removed = clean_markers(data, ['marker.example'])
        self.assertEqual(cleaned['rules'], [{'ip_cidr': ['192.0.2.0/24']}, {'domain': ['keep.test']}])
        self.assertEqual(len(removed), 3)
        self.assertEqual(original, data)
        for extra in [{'invert': True}, {'ip_is_private': True}]:
            with self.assertRaises(ValueError):
                clean_markers({'rules': [{'domain': ['marker.example'], **extra}]}, ['marker.example'])

    def test_native_marker_with_process_condition_does_not_broaden(self):
        data = {'rules': [
            {'domain': ['marker.test'], 'process_name': ['app'], 'source_port': []},
            {'domain': ['marker.test', 'keep.test'], 'process_name': ['app'], 'source_port': []}]}
        cleaned, _ = clean_markers(data, ['marker.test'])
        self.assertEqual(cleaned['rules'], [
            {'domain': ['keep.test'], 'process_name': ['app'], 'source_port': []}])

    def test_native_logical_false_branch_is_preserved(self):
        marker = {'domain': ['marker.test']}
        keep = {'domain': ['keep.test']}
        data = {'rules': [{'type': 'logical', 'mode': 'and', 'rules': [marker, keep]},
                          {'type': 'logical', 'mode': 'or', 'rules': [marker, keep]}]}
        cleaned, _ = clean_markers(data, ['marker.test'])
        self.assertEqual(cleaned['rules'], [{'type': 'logical', 'mode': 'or', 'rules': [keep]}])


class PublisherTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'repo'
        self.bundle = Path(self.tmp.name) / 'bundle'
        self.root.mkdir(); self.bundle.mkdir()
        git(self.root, 'init', '-b', 'main')
        self.config = {'version': 2, 'cache_dir': 'cache', 'output_root': 'out', 'targets': ['mihomo', 'sing-box'],
                       'jobs': [{'id': 'example', 'sources': [{'path': 'rules/input.list'}], 'output': 'rules/example.list'}]}
        self.write(self.root, 'auto/General/config/pipeline.json', self.config)
        self.write(self.root, 'rules/input.list', b'DOMAIN,example.com\n')
        self.write(self.root, 'rules/GeoIP/keep.txt', b'preserve geoip')
        self.write(self.root, 'rules/Anywhere/keep.arrs', b'preserve anywhere')
        git(self.root, 'add', '.')
        git(self.root, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'source')
        self.commit = git(self.root, 'rev-parse', 'HEAD')
        self.write(self.bundle, 'rules/example.list', b'DOMAIN,example.com\n')
        self.write(self.bundle, 'rules/mihomo/example.yaml', b'payload:\n  - "example.com"\n')
        self.write(self.bundle, 'rules/mihomo/example.mrs', b'binary-fixture')
        files = {p.relative_to(self.bundle).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in self.bundle.rglob('*') if p.is_file()}
        self.report = {'version': 2, 'profile': 'full', 'complete': True, 'compile_requested': True,
            'targets': ['mihomo', 'sing-box'], 'provenance': {'source_commit': self.commit, 'upstream_commit': 'a'*40},
            'config_sha256': hashlib.sha256(json.dumps(load(self.root/'auto/General/config/pipeline.json'), sort_keys=True).encode()).hexdigest(),
            'order': ['example'], 'jobs': {'example': {'output': 1}}, 'unexpected_unsupported': {}, 'unsupported': {},
            'inputs': {'rules/input.list': 'unused-by-this-test'}, 'compilers': {'mihomo': 'v1.2.3', 'sing-box': '1.2.4'},
            'files': files, 'artifacts': [{'path': 'rules/mihomo/example.yaml', 'compile_required': True,
                                         'compiled': True, 'binary': 'rules/mihomo/example.mrs'}]}
        self.write(self.bundle, 'build-report.json', self.report)
        self.write(self.bundle, 'mihomo-providers.json', {})
        self.write(self.bundle, 'compiler-lock.json', {'compilers': {'mihomo': {'version': 'v1.2.3'}, 'sing-box': {'version': 'v1.2.4'}}})

    @staticmethod
    def write(root, name, value):
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(value if isinstance(value, bytes) else (json.dumps(value)+'\n').encode())

    def save_report(self):
        self.write(self.bundle, 'build-report.json', self.report)

    def test_hashed_publication_preserves_inputs_and_other_owners(self):
        changed, deleted = publication_plan(self.bundle, self.root, self.commit)
        self.assertEqual(deleted, [])
        apply_files(self.root, changed, deleted)
        self.assertEqual((self.root/'rules/GeoIP/keep.txt').read_bytes(), b'preserve geoip')
        self.assertEqual((self.root/'rules/Anywhere/keep.arrs').read_bytes(), b'preserve anywhere')
        manifest = json.loads((self.root/MANIFEST).read_text())
        self.assertNotIn('rules/input.list', manifest['files'])
        self.assertIn('rules/example.list', manifest['files'])

    def test_publisher_reads_default_yaml_tasks_and_rejects_changed_task(self):
        pipeline = self.root / 'auto/General/config/pipeline.yaml'
        config = {key: value for key, value in self.config.items() if key != 'jobs'}
        config.update(version=3, task_dirs=['tasks'])
        pipeline.write_text(yaml.safe_dump(config), encoding='utf-8')
        task_file = pipeline.parent / 'tasks/example.yaml'
        task_file.parent.mkdir()
        task = {'id': 'example', 'sources': [{'path': 'rules/input.list'}],
                'output': 'rules/example.list', 'remove': None,
                'convert': {'outputs': {'mihomo': 'rules/mihomo/example', 'sing-box': None}}}
        task_file.write_text(yaml.safe_dump(task), encoding='utf-8')
        # 保留旧 JSON，以确认发布器优先读取默认 YAML 及其任务文件。
        git(self.root, 'add', '.')
        git(self.root, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'yaml tasks')
        self.commit = git(self.root, 'rev-parse', 'HEAD')
        self.report['provenance']['source_commit'] = self.commit
        self.report['config_sha256'] = hashlib.sha256(json.dumps(load(pipeline), sort_keys=True).encode()).hexdigest()
        self.save_report()
        changed, deleted = publication_plan(self.bundle, self.root, self.commit)
        self.assertIn('rules/example.list', changed)
        self.assertEqual(deleted, [])
        task['remove'] = {'rules': ['DOMAIN,example.com']}
        task_file.write_text(yaml.safe_dump(task), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, '构建配置与发布配置不同'):
            publication_plan(self.bundle, self.root, self.commit)

    def test_hash_mismatch_is_rejected_before_any_writes(self):
        self.write(self.bundle, 'rules/example.list', b'corrupt')
        with self.assertRaisesRegex(ValueError, '摘要'):
            publication_plan(self.bundle, self.root, self.commit)
        self.assertFalse((self.root/'rules/example.list').exists())

    def test_catalogs_are_published_verified_and_removed_with_owned_outputs(self):
        name = 'rules/mihomo/catalog.md'
        content = b'# mihomo Routing Rule Sets\n'
        self.write(self.bundle, name, content)
        self.report['files'][name] = hashlib.sha256(content).hexdigest()
        self.save_report()
        changed, deleted = publication_plan(self.bundle, self.root, self.commit)
        self.assertEqual(changed[name], content)
        apply_files(self.root, changed, deleted)
        self.write(self.bundle, name, b'corrupt')
        with self.assertRaisesRegex(ValueError, '摘要'):
            publication_plan(self.bundle, self.root, self.commit)
        (self.bundle / name).unlink()
        del self.report['files'][name]
        self.save_report()
        _, deleted = publication_plan(self.bundle, self.root, self.commit)
        self.assertIn(name, deleted)

    def test_run_metadata_alone_does_not_publish(self):
        apply_files(self.root, *publication_plan(self.bundle, self.root, self.commit))
        self.report['provenance'].update(github_run_id='new-run', upstream_commit='b' * 40)
        self.report['incremental'] = {'compile': {'built': 0, 'reused': 1}}
        self.save_report()
        lock = json.loads((self.bundle / 'compiler-lock.json').read_text())
        lock['resolved_at'] = '2026-12-04T00:00:00Z'
        self.write(self.bundle, 'compiler-lock.json', lock)
        self.assertEqual(publication_plan(self.bundle, self.root, self.commit), ({}, []))
        lock['compilers']['mihomo']['version'] = 'v1.2.5'
        self.report['compilers']['mihomo'] = 'v1.2.5'
        self.save_report()
        self.write(self.bundle, 'compiler-lock.json', lock)
        self.assertIn('rules/_meta/compiler-lock.json', publication_plan(self.bundle, self.root, self.commit)[0])

    def test_date_only_snapshots_are_retained_and_published_hashes_stay_true(self):
        name = 'rules/original/example.list'
        original = b'# UPDATED: 2026-12-01 01:02:03\nDOMAIN,a.test\n'
        self.write(self.bundle, name, original)
        self.report['files'][name] = hashlib.sha256(original).hexdigest()
        self.report['snapshots'] = [name]
        self.save_report()
        apply_files(self.root, *publication_plan(self.bundle, self.root, self.commit))
        updated = original.replace(b'12-01', b'12-02')
        self.write(self.bundle, name, updated)
        self.report['files'][name] = hashlib.sha256(updated).hexdigest()
        self.save_report()
        self.assertEqual(publication_plan(self.bundle, self.root, self.commit), ({}, []))
        self.write(self.bundle, 'rules/example.list', b'DOMAIN,new.test\n')
        self.report['files']['rules/example.list'] = sha_for_test = hashlib.sha256(b'DOMAIN,new.test\n').hexdigest()
        self.save_report()
        apply_files(self.root, *publication_plan(self.bundle, self.root, self.commit))
        self.assertEqual((self.root / name).read_bytes(), original)
        published = json.loads((self.root / 'rules/_meta/build-report.json').read_text())
        self.assertEqual(published['files'][name], hashlib.sha256(original).hexdigest())
        self.assertEqual(published['files']['rules/example.list'], sha_for_test)
        self.assertEqual(published['publication']['retained_date_only'][name]['fetched_sha256'], hashlib.sha256(updated).hexdigest())

    def test_noop_does_not_bypass_complete_bundle_validation(self):
        apply_files(self.root, *publication_plan(self.bundle, self.root, self.commit))
        (self.bundle / 'rules/mihomo/example.mrs').unlink()
        with self.assertRaisesRegex(ValueError, '产物缺失'):
            publication_plan(self.bundle, self.root, self.commit)

    def test_partial_build_missing_binary_and_unknown_conversion_are_rejected(self):
        for update in [{'profile': 'local'}, {'complete': False}, {'compile_requested': False},
                       {'unexpected_unsupported': {'x': ['NEW-RULE,value']}}, {'order': []}]:
            original = deepcopy(self.report)
            self.report.update(update); self.save_report()
            with self.subTest(update=update), self.assertRaises(ValueError):
                publication_plan(self.bundle, self.root, self.commit)
            self.report = original
        self.report['artifacts'][0]['compiled'] = False; self.save_report()
        with self.assertRaisesRegex(ValueError, '未完整编译'):
            publication_plan(self.bundle, self.root, self.commit)

    def test_path_escape_and_source_overwrite_are_rejected(self):
        for name in ['rules/../source.py', 'rules/GeoIP/overwrite', 'rules/input.list']:
            original = deepcopy(self.report)
            self.report['files'][name] = 'a'*64; self.save_report()
            with self.subTest(name=name), self.assertRaises(ValueError):
                publication_plan(self.bundle, self.root, self.commit)
            self.report = original

    def test_stale_managed_file_is_deleted_but_manual_edit_blocks_deletion(self):
        self.write(self.root, 'rules/stale.list', b'previous-output')
        digest = hashlib.sha256(b'previous-output').hexdigest()
        self.write(self.root, MANIFEST, {'version': 1, 'files': {'rules/stale.list': digest}})
        _, deleted = publication_plan(self.bundle, self.root, self.commit)
        self.assertEqual(deleted, ['rules/stale.list'])
        self.write(self.root, 'rules/stale.list', b'manual-edit')
        with self.assertRaisesRegex(ValueError, '手工改动'):
            publication_plan(self.bundle, self.root, self.commit)

    def test_remote_advance_cannot_publish_stale_artifacts(self):
        remote = Path(self.tmp.name)/'remote.git'
        subprocess.run(['git', 'init', '--bare', str(remote)], check=True, capture_output=True)
        git(self.root, 'remote', 'add', 'origin', str(remote))
        git(self.root, 'push', '-u', 'origin', 'main')
        other = Path(self.tmp.name)/'other'
        subprocess.run(['git', 'clone', '-b', 'main', str(remote), str(other)], check=True, capture_output=True)
        self.write(other, 'new-input.txt', b'new input')
        git(other, 'add', '.')
        git(other, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'concurrent input')
        git(other, 'push', 'origin', 'main')
        with redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError, '远端分支已更新'):
            publish(self.bundle, self.root, self.commit, apply=True)
        self.assertFalse((self.root/'rules/example.list').exists())

    def test_complete_publication_pushes_one_commit_without_touching_sources(self):
        remote = Path(self.tmp.name)/'remote.git'
        subprocess.run(['git', 'init', '--bare', str(remote)], check=True, capture_output=True)
        git(self.root, 'remote', 'add', 'origin', str(remote))
        git(self.root, 'push', '-u', 'origin', 'main')
        with redirect_stdout(io.StringIO()):
            publish(self.bundle, self.root, self.commit, apply=True)
        self.assertEqual(git(self.root, 'rev-parse', 'origin/main'), git(self.root, 'rev-parse', 'HEAD'))
        self.assertEqual(git(self.root, 'rev-list', '--count', f'{self.commit}..HEAD'), '1')
        self.assertEqual((self.root/'rules/input.list').read_bytes(), b'DOMAIN,example.com\n')


if __name__ == '__main__':
    unittest.main()

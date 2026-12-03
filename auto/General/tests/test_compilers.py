"""正式版解析、版本缓存和安装失败保护；不访问网络或执行下载的二进制。"""
from contextlib import redirect_stdout
import copy
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

MODULE = Path(__file__).resolve().parents[1] / 'tools/install_compilers.py'
SPEC = importlib.util.spec_from_file_location('install_compilers', MODULE)
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)
CONFIG = {'mihomo':{'repository':'MetaCubeX/mihomo', 'channel':'latest-stable'},
          'sing-box':{'repository':'SagerNet/sing-box', 'channel':'latest-stable'}}


def release(name='mihomo', version='v1.2.3', system='windows'):
    filename = installer.asset_name(name, version, system)
    return {'tag_name':version, 'draft':False, 'prerelease':False,
            'assets':[{'name':filename, 'browser_download_url':
                       f"https://github.com/{CONFIG[name]['repository']}/releases/download/{version}/{filename}"}]}


def zip_payload(name, data):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr(name, data)
    return stream.getvalue()


class CompilerTest(unittest.TestCase):
    def resolve(self, versions=('v1.2.3', 'v2.0.0'), system='windows'):
        releases = [json.dumps(release(name, version, system)).encode() for name, version in zip(CONFIG, versions)]
        with patch.object(installer, 'fetch', side_effect=releases):
            return installer.resolve(CONFIG, system, 'amd64')

    def test_stable_resolution_and_cache_follows_version(self):
        first, second = self.resolve(), self.resolve()
        self.assertEqual(first['cache_key'], second['cache_key'])
        self.assertNotEqual(first['cache_key'], self.resolve(('v1.2.4', 'v2.0.0'))['cache_key'])
        self.assertNotEqual(first['cache_key'], self.resolve(system='linux')['cache_key'])
        self.assertEqual(first['compilers']['sing-box']['version'], 'v2.0.0')

    def test_reject_prereleases_drafts_and_pinned_config(self):
        for fields in [{'prerelease':True}, {'draft':True}, {'tag_name':'v1.2.3-alpha.1'},
                       {'tag_name':'v1.2.3-beta.2'}, {'tag_name':'v1.2.3-rc.1'}]:
            with self.subTest(fields=fields), patch.object(installer, 'fetch', return_value=json.dumps({**release(), **fields}).encode()):
                with self.assertRaisesRegex(ValueError, '正式版本'):
                    installer.resolve(CONFIG, 'windows', 'amd64')
        config = copy.deepcopy(CONFIG)
        config['mihomo']['version'] = 'v1.2.3'
        with self.assertRaisesRegex(ValueError, '固定 version'):
            installer.resolve(config, 'windows', 'amd64')

    def test_missing_asset_wrong_url_and_bad_digest(self):
        for change in ['missing', 'url', 'digest']:
            data = release()
            if change == 'missing':
                data['assets'] = []
            elif change == 'url':
                data['assets'][0]['browser_download_url'] = 'https://example.invalid/tool.zip'
            else:
                data['assets'][0]['digest'] = 'sha1:wrong'
            with self.subTest(change=change), patch.object(installer, 'fetch', return_value=json.dumps(data).encode()):
                with self.assertRaises(ValueError):
                    installer.resolve(CONFIG, 'windows', 'amd64')

    def test_archive_layouts(self):
        self.assertEqual(installer.unpack('mihomo', 'm.zip', zip_payload('mihomo-windows-amd64.exe', b'm'), 'windows'), b'm')
        self.assertEqual(installer.unpack('sing-box', 's.zip', zip_payload('sing-box-1.2.3/sing-box.exe', b's'), 'windows'), b's')
        self.assertEqual(installer.unpack('mihomo', 'm.gz', gzip.compress(b'm'), 'linux'), b'm')
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode='w:gz') as archive:
            member = tarfile.TarInfo('sing-box-1.2.3/sing-box')
            member.size = 1
            archive.addfile(member, io.BytesIO(b's'))
        self.assertEqual(installer.unpack('sing-box', 's.tar.gz', stream.getvalue(), 'linux'), b's')

    def test_install_cache_hash_and_repair(self):
        plan = self.resolve()
        payloads = [zip_payload('mihomo.exe', b'mihomo'), zip_payload('sing-box.exe', b'sing-box')]
        for entry, payload in zip(plan['compilers'].values(), payloads):
            entry['digest'] = 'sha256:' + hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory, patch.object(installer.platform, 'system', return_value='Windows'), redirect_stdout(io.StringIO()):
            with patch.object(installer, 'fetch', side_effect=payloads) as fetch:
                installer.install(plan, directory)
                self.assertEqual(fetch.call_count, 2)
            with patch.object(installer, 'fetch', side_effect=AssertionError('cache must avoid download')):
                installer.install(plan, directory)
            (Path(directory)/'mihomo.exe').write_bytes(b'corrupt')
            with patch.object(installer, 'fetch', return_value=payloads[0]) as fetch:
                installer.install(plan, directory)
                self.assertEqual(fetch.call_count, 1)
            self.assertEqual((Path(directory)/'mihomo.exe').read_bytes(), b'mihomo')

    def test_download_failure_preserves_existing_pair(self):
        plan = self.resolve()
        with tempfile.TemporaryDirectory() as directory, patch.object(installer.platform, 'system', return_value='Windows'), redirect_stdout(io.StringIO()):
            root = Path(directory)
            (root/'mihomo.exe').write_bytes(b'old-m')
            (root/'sing-box.exe').write_bytes(b'old-s')
            with patch.object(installer, 'fetch', side_effect=[zip_payload('mihomo.exe', b'new-m'), RuntimeError('offline')]):
                with self.assertRaises(RuntimeError):
                    installer.install(plan, root)
            self.assertEqual((root/'mihomo.exe').read_bytes(), b'old-m')
            self.assertEqual((root/'sing-box.exe').read_bytes(), b'old-s')
            plan['compilers']['mihomo']['digest'] = 'sha256:' + '0'*64
            with patch.object(installer, 'fetch', return_value=zip_payload('mihomo.exe', b'bad')):
                with self.assertRaisesRegex(ValueError, 'SHA-256'):
                    installer.install(plan, root)
            self.assertEqual((root/'mihomo.exe').read_bytes(), b'old-m')

    def test_resolved_cli_does_not_query_latest_again(self):
        plan = self.resolve()
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            lock = Path(directory)/'lock.json'
            lock.write_text(json.dumps(plan), encoding='utf-8')
            with patch.object(installer, 'resolve', side_effect=AssertionError('must not resolve twice')), patch.object(installer, 'install') as install:
                self.assertEqual(installer.main(['--resolved', str(lock), '--output', directory]), 0)
                self.assertEqual(install.call_args.args[0]['compilers'], plan['compilers'])


if __name__ == '__main__':
    unittest.main()

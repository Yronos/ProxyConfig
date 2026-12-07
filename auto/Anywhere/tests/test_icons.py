"""Current icon selection, empty-config removal and safe configuration failures."""

import base64
from contextlib import redirect_stderr
from dataclasses import replace
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from auto.Anywhere import builder


PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8A"
    "AwMCAO+/l9sAAAAASUVORK5CYII="
)
OTHER_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8A"
    "AQUBAScY42YAAAAASUVORK5CYII="
)


def read_icon_headers(path):
    return [line for line in path.read_text(encoding='utf-8').splitlines()
            if line.startswith(('icon-light=', 'icon-dark='))]


class IconTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'icons').mkdir()
        (self.root / 'icons/light.png').write_bytes(PNG)
        (self.root / 'icons/dark.png').write_bytes(OTHER_PNG)
        (self.root / 'rules').mkdir()
        (self.root / 'rules/input.list').write_text(
            'DOMAIN,a.test\nDOMAIN,b.test\nDOMAIN,c.test\n', encoding='utf-8'
        )
        self.output = self.root / 'rules/Anywhere'
        for key, value in (
            ('REPOSITORY_ROOT', self.root),
            ('RULES_DIR', self.root / 'rules'),
            ('OUTPUT_DIR', self.output),
        ):
            patcher = patch.object(builder, key, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.config_path = self.root / 'config.yaml'

    def write_config(self, icons):
        self.config_path.write_text(json.dumps({'rulesets': [{
            'name': 'Example', 'description': 'Test', 'routing': 1,
            'sources': ['input.list'], 'icons': icons,
        }]}), encoding='utf-8')

    def load_config(self, icons):
        self.write_config(icons)
        return builder.load_config(self.config_path)['Example']

    def test_images_round_trip_in_every_split_without_changing_rules_or_stats(self):
        config = self.load_config({'light': 'icons/light.png', 'dark': r'icons\dark.png'})
        with patch.object(builder, 'MAX_RULES_PER_SET', 2):
            baseline = builder.build_rule_set(replace(config, icons=()))
            before = [path.read_text(encoding='utf-8') for path in baseline.output_paths]
            builder.write_index([baseline])
            builder.write_catalog([baseline])
            index = (self.output / 'index.json').read_bytes()
            catalog = (self.output / 'catalog.md').read_bytes()
            result = builder.build_rule_set(config)
            self.assertEqual(len(result.output_paths), 2)
            for path, original in zip(result.output_paths, before):
                headers = read_icon_headers(path)
                self.assertEqual(len(headers), 1)
                decoded = {key: base64.b64decode(value, validate=True)
                           for key, value in (line.split('=', 1) for line in headers)}
                self.assertEqual(decoded, {'icon-light': PNG})
                without_icons = '\n'.join(line for line in path.read_text(encoding='utf-8').splitlines()
                                          if not line.startswith('icon-')) + '\n'
                self.assertEqual(without_icons, original)
            builder.write_index([result])
            builder.write_catalog([result])
            self.assertEqual((self.output / 'index.json').read_bytes(), index)
            self.assertEqual((self.output / 'catalog.md').read_bytes(), catalog)

    def test_light_takes_priority_and_dark_is_used_only_when_light_is_empty(self):
        cases = (
            ({'light': 'icons/light.png', 'dark': 'icons/dark.png'}, 'light', PNG),
            ({'light': '', 'dark': r'icons\dark.png'}, 'dark', OTHER_PNG),
            ({'light': None, 'dark': 'icons/dark.png'}, 'dark', OTHER_PNG),
            ({'light': '  ', 'dark': 'icons/dark.png'}, 'dark', OTHER_PNG),
            ({'light': 'icons/light.png'}, 'light', PNG),
            ({'dark': 'icons/dark.png'}, 'dark', OTHER_PNG),
            ({'light': 'icons/light.png', 'dark': 'icons/missing.png'}, 'light', PNG),
        )
        for value, theme, payload in cases:
            with self.subTest(value=value):
                result = builder.build_rule_set(self.load_config(value))
                self.assertEqual(read_icon_headers(result.output_path),
                                 [f'icon-{theme}=' + base64.b64encode(payload).decode('ascii')])

    def test_empty_config_removes_existing_metadata(self):
        for value in (None, {}, [], '', '  ', {'light': None, 'dark': '  '},
                      {'light': '', 'dark': ''}):
            with self.subTest(value=value):
                result = builder.build_rule_set(self.load_config({'light': 'icons/light.png'}))
                self.assertEqual(len(read_icon_headers(result.output_path)), 1)
                result = builder.build_rule_set(self.load_config(value))
                self.assertEqual(read_icon_headers(result.output_path), [])

    def test_omitted_icons_remove_both_legacy_headers_from_all_split_outputs(self):
        self.write_config(None)
        raw = json.loads(self.config_path.read_text(encoding='utf-8'))
        del raw['rulesets'][0]['icons']
        self.config_path.write_text(json.dumps(raw), encoding='utf-8')
        config = builder.load_config(self.config_path)['Example']
        encoded = base64.b64encode(PNG).decode('ascii')
        with patch.object(builder, 'MAX_RULES_PER_SET', 2):
            result = builder.build_rule_set(config)
            for path in result.output_paths:
                path.write_text(f'icon-light={encoded}\nicon-dark={encoded}\n2,old.test\n',
                                encoding='utf-8')
            result = builder.build_rule_set(config)
            self.assertEqual(len(result.output_paths), 2)
            for path in result.output_paths:
                self.assertEqual(read_icon_headers(path), [])

    def test_legacy_base64_mapping_and_header_list(self):
        encoded = base64.b64encode(PNG).decode('ascii')
        expected = (f'icon-light={encoded}',)
        for value in ({'light': encoded, 'dark': encoded},
                      [f'icon-dark = {encoded}', f'icon-light={encoded}']):
            with self.subTest(value=type(value).__name__):
                self.assertEqual(self.load_config(value).icons, expected)
        self.assertEqual(self.load_config([f'icon-dark={encoded}']).icons,
                         (f'icon-dark={encoded}',))

    def test_invalid_icon_fails_before_downloading_or_replacing_old_outputs(self):
        self.output.mkdir()
        previous = self.output / 'Example.arrs'
        previous.write_bytes(b'name = Example\n2,previous.test\n')
        (self.root / 'icons/empty.png').touch()
        (self.root / 'outside.png').write_bytes(PNG)
        encoded = base64.b64encode(PNG).decode('ascii')
        invalid = (
            {'light': 'icons/missing.png'}, {'light': 'icons/empty.png'},
            {'light': 'icons/../outside.png'}, {'light': 'icons/'},
            {'light': 'https://example.com/icon.png'},
            {'light': f'data:image/png;base64,{encoded}'},
            {'light': 'not base64'}, {'light': True}, {'light': []},
            {'bright': 'icons/light.png'}, True, False, 123, 'icons/light.png',
            ['icon-light=invalid'], [123],
            [f'icon-light={encoded}', f'icon-light={encoded}'],
        )
        for value in invalid:
            with self.subTest(value=value):
                self.write_config(value)
                errors = io.StringIO()
                with patch('sys.argv', ['anywhere', '--config', str(self.config_path)]), \
                     patch.object(builder, 'load_source') as load_source, redirect_stderr(errors):
                    self.assertEqual(builder.main(), 1)
                    load_source.assert_not_called()
                self.assertIn('Example:', errors.getvalue())
                self.assertIn('icon', errors.getvalue())
                self.assertEqual(previous.read_bytes(), b'name = Example\n2,previous.test\n')


if __name__ == '__main__':
    unittest.main()

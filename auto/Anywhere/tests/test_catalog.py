"""Catalog links, split outputs and active-removal accounting."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from auto.Anywhere import builder
from auto.Anywhere.converter import convert_lines


class CatalogTests(unittest.TestCase):
    def test_filter_counts_do_not_change_conversion_api_or_mix_with_skips(self):
        lines = ['DOMAIN,a.test', 'DOMAIN,a.test', 'DOMAIN,new.by_sukka.test',
                 'IP-ASN,123', 'IP-CIDR,invalid']
        stats = {}
        rules, unsupported = convert_lines(iter(lines), stats=stats)
        self.assertEqual((rules, unsupported), convert_lines(lines))
        self.assertEqual(stats, {'markers_removed': 1, 'duplicates': 1})
        self.assertEqual(unsupported, {'IP-ASN': 1, 'IP-CIDR': 1})

    def test_split_outputs_and_exclusions_count_once_and_escape_markdown(self):
        config = builder.RuleSetConfig('a [b]', 'A | B\n<script>', (),
                                       excluded_values=frozenset({'excluded.test'}))
        lines = ['DOMAIN,a.test', 'DOMAIN,b.test', 'DOMAIN,c.test', 'DOMAIN,a.test',
                 'DOMAIN,excluded.test', 'DOMAIN,excluded.test',
                 'DOMAIN,marker.by-sukka.test', 'PROCESS-NAME,example.exe']
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            config = builder.RuleSetConfig(config.name, config.description,
                (builder.Source('local', 'input.list', path='input.list'),),
                excluded_values=config.excluded_values)
            with patch.object(builder, 'OUTPUT_DIR', output), patch.object(builder, 'MAX_RULES_PER_SET', 2), \
                 patch.object(builder, 'load_source', return_value=(lines, 'input.list')):
                result = builder.build_rule_set(config)
                builder.write_catalog([result])
                builder.write_index([result])
                self.assertEqual((result.rule_count, result.removed_count, result.skipped_count), (3, 2, 1))
                self.assertEqual(result.filter_stats['duplicates'], 2)
                self.assertEqual(len(result.output_paths), 2)
                actual = [line for path in result.output_paths for line in path.read_text(encoding='utf-8').splitlines()
                          if line.startswith('2,')]
                self.assertEqual(actual, ['2,a.test', '2,b.test', '2,c.test'])
                catalog = (output / 'catalog.md').read_text(encoding='utf-8')
                self.assertIn('| RULES | REMOVED | SKIPPED | FILES |', catalog)
                self.assertIn('a%20%5Bb%5D_01.arrs', catalog)
                self.assertIn('[ARRS 2/2](a%20%5Bb%5D_02.arrs)', catalog)
                self.assertIn('A &#124; B &lt;script&gt; | 3 | 2 | 1 |', catalog)
                index = json.loads((output / 'index.json').read_text(encoding='utf-8'))
                self.assertEqual((index['total_rules'], index['total_removed'], index['total_skipped']), (3, 2, 1))
                self.assertEqual(index['rule_sets'][0]['files'], ['a [b]_01.arrs', 'a [b]_02.arrs'])
                before = (output / 'catalog.md').read_bytes()
                builder.write_catalog([builder.build_rule_set(config)])
                self.assertEqual((output / 'catalog.md').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()

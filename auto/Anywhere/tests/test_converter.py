"""Regression checks for author-marker cleanup in Anywhere rule sets."""

import unittest

from auto.Anywhere.converter import convert_lines


class SourceMarkerTests(unittest.TestCase):
    def test_existing_marker_domains(self):
        markers = (
            "this_rule_set_is_made_by_sukkaw",
            "this_ruleset_is_made_by_sukkaw",
            "this_ruleset_is_made_by_sukkaw.ruleset.skk.moe",
            "th1s_rule5et_1s_m4d3_by_5ukk4w_ruleset.skk.moe",
            "this_rule_set_is_made_by_sukkaw.skk.moe",
            "7h1s_rul35et_i5_mad3_by_5ukk4w-ruleset.skk.moe",
            "7h15.ru1353t.1s.m4d3.by.5ukk4w.skk.moe",
            "7h15.rul353t.1s.m4d3.by.sukk4w.skk.moe",
        )
        for marker in markers:
            with self.subTest(marker=marker):
                self.assertEqual(convert_lines([f"DOMAIN,{marker}"]), ([], {}))

    def test_new_prefixes_suffixes_and_separators(self):
        lines = (
            "DOMAIN-SUFFIX,new-label.BY_5UKK4W.changed.example.",
            "HOST-SUFFIX,new-label.by-sukk4w.changed.example",
            "DOMAIN-WILDCARD,*.other.by.sukka.example",
            "HOST-WILDCARD,*.other.by.5ukk4w.example",
            "DOMAIN-KEYWORD,new_label_by_sukkaw",
            "HOST-KEYWORD,new_label_by_sukk4w",
            "HOST,label.by_sukka.example,DIRECT",
            "+.other.by_5ukk4w.example",
            ".other.by.sukk4w.example",
            "other.by-sukka.example",
            '- "DOMAIN-SUFFIX,OTHER.BY-SUKKA.EXAMPLE"',
        )
        for line in lines:
            with self.subTest(line=line):
                self.assertEqual(convert_lines([line]), ([], {}))

    def test_ordinary_domains_and_author_names_survive(self):
        lines = [
            "DOMAIN,skk.moe",
            "DOMAIN-SUFFIX,ruleset.skk.moe",
            "DOMAIN,sukkaw.example",
            "DOMAIN,5ukk4w.example",
            "DOMAIN,sukk4w.example",
            "DOMAIN-SUFFIX,by-other.example",
            "DOMAIN,example.com,BY-SUKKA",
            "DOMAIN,example.org # made by sukkaw",
            "DOMAIN-KEYWORD,sukka",
        ]
        expected = [
            (2, "skk.moe"),
            (2, "ruleset.skk.moe"),
            (2, "sukkaw.example"),
            (2, "5ukk4w.example"),
            (2, "sukk4w.example"),
            (2, "by-other.example"),
            (2, "example.com"),
            (2, "example.org"),
            (3, "sukka"),
        ]
        self.assertEqual(convert_lines(lines), (expected, {}))

    def test_order_deduplication_and_unsupported_counts(self):
        lines = [
            "DOMAIN,EXAMPLE.COM",
            "DOMAIN,new.by_5ukk4w.example",
            "HOST-SUFFIX,example.com",
            "DOMAIN-KEYWORD,example",
            "IP-CIDR,192.0.2.10/24,no-resolve",
            "IP-CIDR6,2001:db8::1/32,no-resolve",
            "PROCESS-NAME,by-sukka.exe",
            "URL-REGEX,^https://by-sukka.example/",
            "DOMAIN-WILDCARD,by-sukka.*.example",
            "DOMAIN-SUFFIX,last.example",
        ]
        self.assertEqual(
            convert_lines(iter(lines)),
            (
                [
                    (2, "example.com"),
                    (3, "example"),
                    (0, "192.0.2.0/24"),
                    (1, "2001:db8::/32"),
                    (2, "last.example"),
                ],
                {"PROCESS-NAME": 1, "URL-REGEX": 1, "DOMAIN-WILDCARD": 1},
            ),
        )


if __name__ == "__main__":
    unittest.main()

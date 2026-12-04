"""与具体输出格式无关的规则解析、标准化、过滤和去重。"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


DEFAULT_RULE_TYPES = frozenset(
    {
        "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
        "DOMAIN-REGEX", "IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP",
        "USER-AGENT", "URL-REGEX", "PROCESS-NAME", "PROCESS-PATH",
        "DEST-PORT", "SRC-IP", "SRC-PORT", "RULE-SET", "DOMAIN-SET",
    }
)

CASE_INSENSITIVE_VALUE_TYPES = frozenset(
    {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
     "DOMAIN-REGEX", "USER-AGENT", "PROCESS-NAME", "PROCESS-PATH"}
)


@dataclass(frozen=True)
class Rule:
    type: str
    value: str
    extra: tuple[str, ...] = ()

    @property
    def key(self) -> str:
        value = self.value.lower() if self.type in CASE_INSENSITIVE_VALUE_TYPES else self.value
        return f"{self.type},{value}"

    def render(self, include_extra: bool = False) -> str:
        fields = [self.type, self.value]
        if include_extra:
            fields.extend(self.extra)
        return ",".join(fields)


def strip_inline_comment(line: str) -> str:
    return re.sub(r"\s+#.*$", "", line).strip()


def parse_rule(line: str, valid_types: Iterable[str] = DEFAULT_RULE_TYPES) -> Rule | None:
    stripped = line.strip()
    if not stripped or stripped.startswith(("#", "//", ";")):
        return None
    stripped = strip_inline_comment(stripped)
    parts = [part.strip() for part in stripped.split(",")]
    if len(parts) < 2:
        return None
    rule_type = parts[0].upper()
    if rule_type not in valid_types or not parts[1]:
        return None
    return Rule(rule_type, parts[1], tuple(part for part in parts[2:] if part))


def normalize_rule(
    line: str, *, include_extra: bool = False,
    valid_types: Iterable[str] = DEFAULT_RULE_TYPES,
) -> str | None:
    rule = parse_rule(line, valid_types)
    return rule.render(include_extra=include_extra) if rule else None


def parse_rules(
    content: str, valid_types: Iterable[str] = DEFAULT_RULE_TYPES
) -> list[Rule]:
    return [rule for line in content.splitlines() if (rule := parse_rule(line, valid_types))]


def filter_rules(
    source: Iterable[str], *, remove_exact: Iterable[str] = (),
    remove_contains: Iterable[str] = (), add: Iterable[str] = (),
    valid_types: Iterable[str] = DEFAULT_RULE_TYPES,
) -> tuple[list[str], dict[str, int]]:
    exact_keys = {
        rule.key for value in remove_exact if (rule := parse_rule(value, valid_types))
    }
    contains = tuple(value.lower() for value in remove_contains if value.strip())
    output: list[str] = []
    seen: set[str] = set()
    source_total = removed = duplicates = added = 0

    for line in source:
        rule = parse_rule(line, valid_types)
        if rule is None:
            continue
        source_total += 1
        normalized = rule.render()
        if rule.key in exact_keys or any(value in normalized.lower() for value in contains):
            removed += 1
            continue
        if rule.key in seen:
            duplicates += 1
            continue
        seen.add(rule.key)
        output.append(normalized)

    for line in add:
        rule = parse_rule(line, valid_types)
        if rule is None or rule.key in seen:
            continue
        seen.add(rule.key)
        output.append(rule.render())
        added += 1

    return output, {
        "source_total": source_total, "removed": removed,
        "duplicates": duplicates, "added": added, "output_total": len(output),
    }

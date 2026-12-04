"""domainset 解析及域名后缀保留/剔除策略。"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Literal


def parse_domainset_line(raw: str) -> tuple[str, str] | None:
    line = raw.strip()
    if not line or line.startswith(("#", "//", ";")):
        return None
    if line.startswith("."):
        return "DOMAIN-SUFFIX", line[1:].lower()
    return "DOMAIN", line.lower()


@dataclass(frozen=True)
class DomainSuffixFilter:
    suffixes: frozenset[str]
    mode: Literal["allow", "deny"] = "deny"

    def __init__(self, suffixes: Iterable[str], mode: Literal["allow", "deny"] = "deny"):
        if mode not in {"allow", "deny"}:
            raise ValueError("mode 必须为 allow 或 deny")
        normalized = frozenset(value.strip().lower().lstrip(".") for value in suffixes if value.strip())
        object.__setattr__(self, "suffixes", normalized)
        object.__setattr__(self, "mode", mode)

    def match(self, domain: str) -> str | None:
        labels = domain.lower().strip(".").split(".")
        for size in range(len(labels), 0, -1):
            candidate = ".".join(labels[-size:])
            if candidate in self.suffixes:
                return candidate
        return None

    def keep(self, domain: str) -> tuple[bool, str | None]:
        matched = self.match(domain)
        return ((matched is not None) if self.mode == "allow" else (matched is None), matched)

    def process(self, lines: Iterable[str]) -> tuple[list[str], Counter[str], dict[str, int]]:
        kept: list[str] = []
        removed = Counter()
        total = 0
        seen: set[str] = set()
        for raw in lines:
            parsed = parse_domainset_line(raw)
            if parsed is None:
                continue
            total += 1
            rule_type, domain = parsed
            should_keep, matched = self.keep(domain)
            rendered = f"{rule_type},{domain}"
            if should_keep:
                if rendered not in seen:
                    seen.add(rendered)
                    kept.append(rendered)
            else:
                removed[matched or domain.rsplit(".", 1)[-1]] += 1
        return kept, removed, {
            "total": total, "kept": len(kept), "removed": sum(removed.values())
        }

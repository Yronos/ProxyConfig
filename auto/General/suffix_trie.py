"""用于域名规则覆盖判断的反向后缀树。"""

from __future__ import annotations

from collections.abc import Iterable


class SuffixTrie:
    _END = ""

    def __init__(self, suffixes: Iterable[str] = ()) -> None:
        self.root: dict[str, dict] = {}
        for suffix in suffixes:
            self.add(suffix)

    def add(self, suffix: str) -> None:
        node = self.root
        labels = suffix.lower().strip(".").split(".")
        for label in reversed(labels):
            node = node.setdefault(label, {})
        node[self._END] = {}

    def covers(self, domain: str) -> bool:
        node = self.root
        for label in reversed(domain.lower().strip(".").split(".")):
            if self._END in node:
                return True
            if label not in node:
                return False
            node = node[label]
        return self._END in node

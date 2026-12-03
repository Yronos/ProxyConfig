"""按类型批量剔除：不限客户端支持列表，未知但合法的类型也可以配置。"""
from collections import Counter
import re
from ..model import ALIASES


def normalize_types(values):
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise ValueError("规则类型必须是字符串数组")
    normalized = set()
    for value in values:
        kind = value.strip().upper()
        if kind != "*" and not re.fullmatch(r"[A-Z][A-Z0-9-]*", kind):
            raise ValueError(f"无效规则类型: {value!r}；使用完整类型名或 *")
        normalized.add(ALIASES.get(kind, kind))
    return frozenset(normalized)


def drop_rule_types(rules, types):
    """O(n) 扫描；* 剔除全部类型。返回各类型实际剔除条数。"""
    rejected = normalize_types(types)
    kept, counts = [], Counter()
    for rule in rules:
        if "*" in rejected or rule.kind in rejected:
            counts[rule.kind] += 1
        else:
            kept.append(rule)
    return kept, dict(sorted(counts.items()))

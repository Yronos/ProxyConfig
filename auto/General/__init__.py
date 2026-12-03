"""auto 目录下规则处理脚本共享的通用能力。"""

from .domain_suffix import DomainSuffixFilter, parse_domainset_line
from .io import (
    NetworkError,
    ResponseTooLargeError,
    SourceOptions,
    atomic_write_text,
    cache_is_valid,
    cache_path_for,
    fetch_bytes,
    fetch_text,
    is_url,
    read_source_lines,
    read_source_text,
)
from .rules import (
    DEFAULT_RULE_TYPES,
    Rule,
    filter_rules,
    normalize_rule,
    parse_rule,
    parse_rules,
)

__all__ = [
    "DEFAULT_RULE_TYPES",
    "DomainSuffixFilter",
    "NetworkError",
    "ResponseTooLargeError",
    "Rule",
    "SourceOptions",
    "atomic_write_text",
    "cache_is_valid",
    "cache_path_for",
    "fetch_bytes",
    "fetch_text",
    "filter_rules",
    "is_url",
    "normalize_rule",
    "parse_domainset_line",
    "parse_rule",
    "parse_rules",
    "read_source_lines",
    "read_source_text",
]

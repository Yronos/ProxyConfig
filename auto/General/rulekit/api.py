"""供其他 Python 程序调用的无文件副作用接口；参数见 docs/API.md。"""
from .model import Rule, parse, unique
from .filter import apply, drop_rule_types, Coverage, SuffixIndex, regional
from .convert import load_adapter, render_list
from .filter.selection import RuleSelector, select_rules
from .filter.cidr import operate as cidr_operate
from .filter.merge import merge_covered


def filter_text(text, policy=None, *, format="rules", references="", reference_format="rules"):
    """解析并过滤文本，返回 (list[Rule], 统计 dict)；不下载、不写入。"""
    return apply(parse(text, format), policy or {}, parse(references, reference_format))


def convert_rules(rules, target):
    """返回 (产物描述列表, 不支持规则列表)；不隐式过滤、不执行编译器。"""
    return load_adapter(target).convert(rules)


__all__ = ["Rule", "parse", "unique", "apply", "drop_rule_types", "Coverage",
           "SuffixIndex", "regional", "filter_text", "convert_rules", "render_list",
           "RuleSelector", "select_rules", "cidr_operate", "merge_covered"]

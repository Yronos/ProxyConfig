"""按固定顺序组合公共过滤操作，返回规则和统计。"""
from collections import Counter
from ..model import Rule, parse, unique
from .types import drop_rule_types
from .regional import regional
from .selection import RuleSelector
from .merge import merge_covered


def apply(rules, policy, references=()):
    # 所有调用入口统一解析文本策略，包含 CIDR 后处理和独立转换配置。
    policy = dict(policy)
    for key in ("remove", "add", "coverage", "remove_coverage"):
        if key + "_rules" not in policy:
            values = policy.get(key, [])
            if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
                raise ValueError(f"{key} 必须是规则字符串数组")
            policy[key + "_rules"] = parse("\n".join(values))
    before = len(rules)
    exact_line = policy.get("exact_match") == "line"
    rules = unique(rules, exact_line=exact_line)
    duplicates = before - len(rules)
    rules, type_removed = drop_rule_types(rules, policy.get("drop_types", []))
    mode = policy.get("mode", "exact")
    keep = RuleSelector(policy, references)
    output = [r for r in rules if keep(r)]
    if mode == "regional":
        output = regional(output, policy)
    rewrite = set(policy.get("suffix_to_domain", []))
    output = [Rule("DOMAIN", r.value, r.options) if r.kind == "DOMAIN-SUFFIX" and r.value in rewrite else r for r in output]
    # 改写类型和手工添加也必须遵循类型剔除策略。
    output, rewritten_removed = drop_rule_types(output, policy.get("drop_types", []))
    type_removed = dict(Counter(type_removed) + Counter(rewritten_removed))
    kept = len(output)
    additions, add_type_removed = drop_rule_types(policy.get("add_rules", []), policy.get("drop_types", []))
    for rule in additions:
        if policy.get("add_overrides_exclude", True) or keep(rule):
            output.append(rule)
    output = unique(output, exact_line=exact_line)
    added = len(output) - kept
    merged = 0
    if policy.get("merge_covered", False):
        output, merged = merge_covered(output)
    if policy.get("sort", False):
        output.sort(key=lambda r: r.render())
    return output, {"input": before, "duplicates": duplicates, "removed": before - duplicates - kept,
                    "added": added, "merged": merged, "output": len(output),
                    "type_removed": type_removed, "add_type_removed": add_type_removed,
                    "types": dict(sorted(Counter(r.kind for r in output).items()))}

"""纯过滤函数；不下载、不写文件、不理解目标客户端格式。"""
from collections import Counter
from ..model import Rule, parse, unique
from .types import drop_rule_types


class SuffixIndex:
    """反向域名树：查找成本取决于域名层级，而非规则集大小。"""
    def __init__(self, suffixes=()):
        self.root = {}
        for suffix in suffixes:
            node = self.root
            for label in reversed(suffix.lower().strip(".").split(".")):
                node = node.setdefault(label, {})
            node[""] = True

    def covers(self, domain):
        node = self.root
        for label in reversed(domain.lower().strip(".").split(".")):
            if "" in node:
                return True
            if label not in node:
                return False
            node = node[label]
        return "" in node


class Coverage:
    def __init__(self, rules):
        self.exact = {r.value for r in rules if r.kind == "DOMAIN"}
        self.suffix = SuffixIndex(r.value for r in rules if r.kind == "DOMAIN-SUFFIX")
        self.keywords = {r.value for r in rules if r.kind == "DOMAIN-KEYWORD"}

    def covers(self, rule):
        if rule.kind == "DOMAIN-KEYWORD":
            return rule.value in self.keywords
        if rule.kind not in {"DOMAIN", "DOMAIN-SUFFIX"}:
            return False
        return ((rule.kind == "DOMAIN" and rule.value in self.exact)
                or self.suffix.covers(rule.value)
                or any(word in rule.value for word in self.keywords))


def regional(rules, policy):
    """保留原区域变体启发式；集合按不同域名计数，重复行不触发阈值。"""
    regional_tlds = set(policy["regional_tlds"])
    second = set(policy["second_level_indicators"])
    special = set(policy["special_purpose_cctlds"]) | set(policy["generic_tlds"])
    info, variants = {}, {}
    for rule in rules:
        if rule.kind not in {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"}:
            continue
        parts = rule.value.split(".")
        if len(parts) < 2:
            continue
        multi = len(parts) >= 3 and parts[-2] in second and parts[-1] in regional_tlds
        if multi or (parts[-1] in regional_tlds and parts[-1] not in special):
            base = parts[-3] if multi else parts[-2]
            info[rule.key] = base
            variants.setdefault(base, set()).add(rule.value)
    rejected = {key for key, values in variants.items() if len(values) >= policy.get("threshold", 5)}
    return [r for r in rules if info.get(r.key) not in rejected]


def apply(rules, policy, references=()):
    # 所有调用入口统一解析文本策略，包含 CIDR 后处理和独立转换配置。
    policy = dict(policy)
    for key in ("remove", "add", "coverage"):
        if key + "_rules" not in policy:
            values = policy.get(key, [])
            if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
                raise ValueError(f"{key} 必须是规则字符串数组")
            policy[key + "_rules"] = parse("\n".join(values))
    before = len(rules)
    rules = unique(rules)
    duplicates = before - len(rules)
    rules, type_removed = drop_rule_types(rules, policy.get("drop_types", []))
    mode = policy.get("mode", "exact")
    remove = set(tuple(x) for x in policy.get("remove_keys", []))
    remove.update(r.key for r in policy.get("remove_rules", []))
    remove.update(r.key for r in references if mode == "exact")
    contains = tuple(s.strip().lower() for s in policy.get("remove_contains", []) if s.strip())
    # 上游标记兼容旧转换脚本的策略，过滤仍在公共层完成。
    compact = lambda value: value.lower().translate(str.maketrans('', '', '-_.'))
    markers = tuple(compact(s) for s in policy.get("remove_markers", []) if s.strip())
    coverage = Coverage([*references, *policy.get("coverage_rules", [])])
    suffixes = SuffixIndex(policy.get("suffixes", []))

    def keep(rule):
        if markers and any(marker in compact(rule.value) for marker in markers):
            return False
        if rule.key in remove or any(s in rule.render().lower() for s in contains):
            return False
        if mode in {"covered", "uncovered"}:
            return coverage.covers(rule) == (mode == "covered")
        if mode in {"suffix_allow", "suffix_deny"}:
            return suffixes.covers(rule.value) == (mode == "suffix_allow")
        return True

    if mode not in {"exact", "covered", "uncovered", "suffix_allow", "suffix_deny", "regional"}:
        raise ValueError(f"未知过滤模式: {mode}")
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
    output = unique(output)
    if policy.get("sort", False):
        output.sort(key=lambda r: r.render())
    return output, {"input": before, "duplicates": duplicates, "removed": before - duplicates - kept,
                    "added": len(output) - kept, "output": len(output),
                    "type_removed": type_removed, "add_type_removed": add_type_removed,
                    "types": dict(sorted(Counter(r.kind for r in output).items()))}

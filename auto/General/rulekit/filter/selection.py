"""可单独复用的规则选择器：精确、包含、标记、覆盖和后缀判定。"""
from ..model import parse
from .matching import Coverage, SuffixIndex


class RuleSelector:
    """预建索引后重复调用 selector(rule)，避免逐条重建集合和域名树。"""
    def __init__(self, policy, references=()):
        self.mode = policy.get("mode", "exact")
        if self.mode not in {"exact", "covered", "uncovered", "suffix_allow", "suffix_deny", "regional"}:
            raise ValueError(f"未知过滤模式: {self.mode}")
        self.exact_match = policy.get("exact_match", "value")
        if self.exact_match not in {"value", "line"}:
            raise ValueError("exact_match 必须是 value 或 line")
        self.remove_keys = {tuple(x) for x in policy.get("remove_keys", [])}
        removal = policy["remove_rules"] if "remove_rules" in policy else parse("\n".join(policy.get("remove", [])))
        self.remove = {self.identity(r) for r in removal}
        self.remove.update(self.identity(r) for r in references if self.mode == "exact")
        self.contains = tuple(s.strip().lower() for s in policy.get("remove_contains", []) if s.strip())
        self.markers = tuple(self.compact(s) for s in policy.get("remove_markers", []) if s.strip())
        coverage = policy["coverage_rules"] if "coverage_rules" in policy else parse("\n".join(policy.get("coverage", [])))
        self.coverage = Coverage([*references, *coverage], policy.get("coverage_scope", "domains"))
        excluded = policy["remove_coverage_rules"] if "remove_coverage_rules" in policy else parse("\n".join(policy.get("remove_coverage", [])))
        self.excluded_coverage = Coverage(excluded, policy.get("coverage_scope", "domains"))
        self.suffixes = SuffixIndex(policy.get("suffixes", []))

    @staticmethod
    def compact(value):
        return value.lower().translate(str.maketrans('', '', '-_.'))

    def identity(self, rule):
        return (rule.original or rule.render()) if self.exact_match == "line" else rule.key

    def __call__(self, rule):
        if self.excluded_coverage.covers(rule):
            return False
        if self.markers and any(marker in self.compact(rule.value) for marker in self.markers):
            return False
        if rule.key in self.remove_keys or self.identity(rule) in self.remove or any(s in rule.render().lower() for s in self.contains):
            return False
        if self.mode in {"covered", "uncovered"}:
            return self.coverage.covers(rule) == (self.mode == "covered")
        if self.mode in {"suffix_allow", "suffix_deny"}:
            return self.suffixes.covers(rule.value) == (self.mode == "suffix_allow")
        return True


def select_rules(rules, policy, references=()):
    """只应用选择条件；类型删除、regional、追加和改写由 apply 按固定顺序组合。"""
    selector = RuleSelector(policy, references)
    return [rule for rule in rules if selector(rule)]

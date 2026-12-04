"""区域域名策略；只接收规则与策略，不访问网络和文件。"""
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

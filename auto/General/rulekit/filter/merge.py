"""可选覆盖合并：只移除已被现有宽规则完整覆盖的项，不创建更宽的新规则。"""
import ipaddress
from .matching import SuffixIndex


def merge_covered(rules):
    """默认流水线不调用；保留顺序、不同选项、策略尾字段和无法证明包含的类型。"""
    def eligible(rule):
        if rule.kind not in {"DOMAIN", "DOMAIN-SUFFIX", "IP-CIDR", "IP-CIDR6", "SRC-IP-CIDR"}:
            return False
        # 原客户端的策略字段有可能不同，不将其误当成同一个规则集的冗余项。
        return not rule.original or all(part.strip() == "no-resolve" for part in rule.original.split(',')[2:])

    suffix_values, networks = {}, {}
    for rule in rules:
        if not eligible(rule):
            continue
        if rule.kind == "DOMAIN-SUFFIX":
            suffix_values.setdefault(rule.options, set()).add(rule.value)
        elif rule.kind in {"IP-CIDR", "IP-CIDR6", "SRC-IP-CIDR"}:
            net = ipaddress.ip_network(rule.value, strict=False)
            networks.setdefault((rule.kind, rule.options, net.version), set()).add((int(net.network_address), net.prefixlen))
    indexes = {options: SuffixIndex(values) for options, values in suffix_values.items()}
    kept = []
    for rule in rules:
        covered = False
        if eligible(rule) and rule.kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
            index = indexes.get(rule.options)
            if index:
                # DOMAIN-SUFFIX 只查严格父后缀，不能让规则自己覆盖自己。
                value = rule.value if rule.kind == "DOMAIN" else rule.value.partition('.')[2]
                covered = bool(value) and index.covers(value)
        elif eligible(rule):
            net = ipaddress.ip_network(rule.value, strict=False)
            number, bits = int(net.network_address), net.max_prefixlen
            refs = networks.get((rule.kind, rule.options, net.version), set())
            covered = any(((number >> (bits - prefix)) << (bits - prefix), prefix) in refs for prefix in range(net.prefixlen))
        if not covered:
            kept.append(rule)
    return kept, len(rules) - len(kept)

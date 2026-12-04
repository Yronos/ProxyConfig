"""可独立复用的域名边界与覆盖索引。"""
import ipaddress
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
    def __init__(self, rules, scope="domains"):
        if scope not in {"domains", "all"}:
            raise ValueError("coverage_scope 必须是 domains 或 all")
        self.scope = scope
        self.exact = {r.value for r in rules if r.kind == "DOMAIN"}
        self.suffix = SuffixIndex(r.value for r in rules if r.kind == "DOMAIN-SUFFIX")
        self.keywords = {r.value for r in rules if r.kind == "DOMAIN-KEYWORD"}
        self.full = {(r.kind, r.value, r.options) for r in rules} if scope == "all" else set()
        self.networks = {}
        if scope == "all":
            for rule in rules:
                if rule.kind in {"IP-CIDR", "IP-CIDR6", "SRC-IP-CIDR"}:
                    net = ipaddress.ip_network(rule.value, strict=False)
                    self.networks.setdefault((rule.kind, rule.options, net.version), set()).add((int(net.network_address), net.prefixlen))

    def covers(self, rule):
        if self.scope == "all":
            if (rule.kind, rule.value, rule.options) in self.full:
                return True
            if rule.kind in {"IP-CIDR", "IP-CIDR6", "SRC-IP-CIDR"}:
                net = ipaddress.ip_network(rule.value, strict=False)
                refs = self.networks.get((rule.kind, rule.options, net.version), set())
                number, bits = int(net.network_address), net.max_prefixlen
                return any(((number >> (bits - prefix)) << (bits - prefix), prefix) in refs
                           for prefix in range(net.prefixlen + 1))
        if rule.kind == "DOMAIN-KEYWORD":
            return rule.value in self.keywords
        if rule.kind not in {"DOMAIN", "DOMAIN-SUFFIX"}:
            return False
        return ((rule.kind == "DOMAIN" and rule.value in self.exact)
                or self.suffix.covers(rule.value)
                or any(word in rule.value for word in self.keywords))

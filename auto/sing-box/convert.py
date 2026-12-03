"""sing-box 输出适配器：每种字段一个规则对象，确保源列表各项之间保持 OR。"""
import json

FIELDS = {
    "DOMAIN": "domain", "DOMAIN-SUFFIX": "domain_suffix", "DOMAIN-KEYWORD": "domain_keyword",
    "DOMAIN-REGEX": "domain_regex", "IP-CIDR": "ip_cidr", "IP-CIDR6": "ip_cidr",
    "SRC-IP-CIDR": "source_ip_cidr", "DST-PORT": "port", "SRC-PORT": "source_port",
    "NETWORK": "network", "PROCESS-NAME": "process_name", "PROCESS-PATH": "process_path",
    "PROCESS-PATH-REGEX": "process_path_regex",
}


def convert(rules):
    groups, unsupported = {}, []
    for rule in rules:
        field = FIELDS.get(rule.kind)
        if field is None:
            unsupported.append(rule.render())
            continue
        value = rule.value
        if field in {"port", "source_port"}:
            if "-" in value or ":" in value:
                parts = value.replace("-", ":").split(":")
                if len(parts) != 2 or not all(p.isdigit() for p in parts) or not 0 <= int(parts[0]) <= int(parts[1]) <= 65535:
                    raise ValueError(f"端口范围无效: {rule.render()}")
                field += "_range"
                value = ":".join(parts)
            else:
                value = int(value)
                if not 0 <= value <= 65535:
                    raise ValueError(f"端口无效: {rule.render()}")
        if field == "network":
            value = value.lower()
            if value not in {"tcp", "udp"}:
                raise ValueError(f"网络类型无效: {rule.render()}")
        groups.setdefault(field, {})[value] = None
    content = {"version": 2, "rules": [{field: list(values)} for field, values in groups.items()]}
    # 不生成 [{}]：空规则对象会匹配所有流量。
    return [{"suffix": ".json", "content": json.dumps(content, ensure_ascii=False, indent=2) + "\n",
             "compile": bool(groups), "subset": False}], unsupported


def compile_command(binary, source, target, behavior=None):
    return [binary, "rule-set", "compile", "--output", str(target), str(source)]

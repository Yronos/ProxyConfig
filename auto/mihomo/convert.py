"""mihomo 输出适配器。混合规则用 classical，MRS 按 domain/ipcidr 分开。"""
import json

DOMAIN = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-WILDCARD"}
IP = {"IP-CIDR", "IP-CIDR6"}
CLASSICAL = DOMAIN | IP | {
    "DOMAIN-KEYWORD", "DOMAIN-REGEX", "IP-ASN", "GEOIP", "GEOSITE",
    "PROCESS-NAME", "PROCESS-PATH", "PROCESS-NAME-REGEX", "PROCESS-PATH-REGEX",
    "SRC-IP-CIDR", "DST-PORT", "SRC-PORT", "NETWORK", "IN-PORT", "IN-TYPE",
    "IN-USER", "IN-NAME", "UID", "DSCP",
}


def yaml_payload(values):
    # JSON 双引号字符串也是合法 YAML 标量，可靠转义引号、反斜杠与正则。
    return "payload:\n" + "".join("  - " + json.dumps(x, ensure_ascii=False) + "\n" for x in values) if values else "payload: []\n"


def convert(rules):
    supported = [r for r in rules if r.kind in CLASSICAL]
    unsupported = [r.render() for r in rules if r.kind not in CLASSICAL]
    domain = ["+." + r.value if r.kind == "DOMAIN-SUFFIX" else r.value for r in supported if r.kind in DOMAIN]
    cidr = [r.value for r in supported if r.kind in IP]
    # no-resolve 只能在 classical 中保留，因此这种情况不能以纯 IP 替代主文件。
    all_domain = bool(supported) and all(r.kind in DOMAIN and not r.options for r in supported)
    all_ip = bool(supported) and all(r.kind in IP and not r.options for r in supported)
    behavior = "domain" if all_domain else "ipcidr" if all_ip else "classical"
    values = domain if all_domain else cidr if all_ip else [r.render() for r in supported]
    outputs = [{"suffix": ".yaml", "content": yaml_payload(values), "behavior": behavior,
                "compile": behavior != "classical" and bool(values), "subset": False, "rule_count": len(values)}]
    if behavior == "classical":
        for suffix, group, kind in [(".domain.yaml", domain, "domain"), (".ipcidr.yaml", cidr, "ipcidr")]:
            if group:
                outputs.append({"suffix": suffix, "content": yaml_payload(group), "behavior": kind,
                                "compile": True, "subset": True, "rule_count": len(group)})
    return outputs, unsupported


def compile_command(binary, source, target, behavior):
    return [binary, "convert-ruleset", behavior, "yaml", str(source), str(target)]

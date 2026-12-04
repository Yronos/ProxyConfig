"""中间表示：保留规则类型，避免把域名、IP 和进程规则混成纯文本值。"""
from dataclasses import dataclass, field
import ipaddress
import re

ALIASES = {"HOST": "DOMAIN", "HOST-SUFFIX": "DOMAIN-SUFFIX",
           "HOST-KEYWORD": "DOMAIN-KEYWORD", "IP6-CIDR": "IP-CIDR6",
           "DEST-PORT": "DST-PORT", "SRC-IP": "SRC-IP-CIDR"}
DOMAIN_TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD"}
IP_TYPES = {"IP-CIDR", "IP-CIDR6", "SRC-IP-CIDR"}


@dataclass(frozen=True, slots=True)
class Rule:
    kind: str
    value: str
    options: tuple[str, ...] = ()
    # 严格文本匹配保留源行；不参与普通规则等价比较和客户端渲染。
    original: str | None = field(default=None, compare=False)

    @property
    def key(self):
        # 正则、进程名和路径在部分平台区分大小写，不得统一 lower()。
        return self.kind, self.value

    def render(self):
        return ",".join((self.kind, self.value, *self.options))


def parse(text: str, format: str = "rules") -> list[Rule]:
    if format not in {"rules", "domainset", "cidr", "auto"}:
        raise ValueError(f"未知输入格式: {format}")
    result = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"\s+#.*$", "", raw.lstrip("\ufeff").strip())
        if not line or line.startswith(("#", "//", ";")):
            continue
        try:
            if "," in line and format in {"rules", "auto"}:
                kind, rest = line.split(",", 1)
                kind = ALIASES.get(kind.upper().strip(), kind.upper().strip())
                if not re.fullmatch(r"[A-Z][A-Z0-9-]*", kind):
                    raise ValueError("规则类型无效")
                # 正则中的逗号（例如 {1,3}）属于表达式，不能按普通规则截断。
                fields = [rest.strip()] if "REGEX" in kind or kind in {"AND", "OR", "NOT", "SUB-RULE"} else [x.strip() for x in rest.split(",")]
                value = fields[0].strip('"\'')
                options = tuple(x for x in fields[1:] if x == "no-resolve")
            elif format in {"cidr", "auto"} and (":" in line or "/" in line or re.fullmatch(r"\d+\.\d+\.\d+\.\d+", line)):
                net = ipaddress.ip_network(line, strict=False)
                kind, value, options = ("IP-CIDR" if net.version == 4 else "IP-CIDR6"), str(net), ()
            elif format == "cidr":
                net = ipaddress.ip_network(line, strict=False)
                kind, value, options = ("IP-CIDR" if net.version == 4 else "IP-CIDR6"), str(net), ()
            elif format in {"domainset", "auto"}:
                kind = "DOMAIN-SUFFIX" if line.startswith((".", "+.")) else "DOMAIN"
                value, options = line.removeprefix("+").lstrip("."), ()
                if "," in value or any(c.isspace() for c in value) or "/" in value:
                    raise ValueError("域名格式无效")
            else:
                raise ValueError("应为 TYPE,value 格式")
            if not value:
                raise ValueError("规则值为空")
            if kind in DOMAIN_TYPES:
                value = value.lower()
            if kind in IP_TYPES:
                net = ipaddress.ip_network(value, strict=False)
                if kind == "IP-CIDR6" and net.version != 6:
                    raise ValueError("IP-CIDR6 必须是 IPv6")
                value = str(net)
                if kind == "IP-CIDR" and net.version == 6:
                    kind = "IP-CIDR6"
            result.append(Rule(kind, value, options, line))
        except ValueError as error:
            raise ValueError(f"第 {number} 行 {line!r}: {error}") from error
    return result


def unique(rules, *, exact_line=False):
    """集合辅助去重，保持首条规则及顺序，复杂度 O(n)。"""
    seen = set()
    output = []
    for rule in rules:
        # no-resolve 会影响行为，不能在格式转换时丢失。
        key = (rule.original or rule.render()) if exact_line else (rule.key, rule.options)
        if key not in seen:
            seen.add(key)
            output.append(rule)
    return output

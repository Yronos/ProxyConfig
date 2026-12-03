"""原生 JSON 仅按配置移除标记域名，保留逻辑结构；不允许变成匹配全部。"""
from copy import deepcopy


def clean_markers(data, markers):
    compact = lambda s: s.lower().translate(str.maketrans('', '', '-_.'))
    patterns = [compact(s) for s in markers]
    removed = []

    def visit(rule):
        rule = deepcopy(rule)
        original = deepcopy(rule)
        if rule.get('type') == 'logical':
            children = [visit(child) for child in rule['rules']]
            if children != original['rules'] and rule.get('invert'):
                raise ValueError('标记过滤不改写 invert 逻辑规则，请提供专用配置')
            mode = rule.get('mode')
            if mode not in {'and', 'or'}:
                raise ValueError('未知原生逻辑规则 mode')
            if mode == 'and' and any(child is None for child in children):
                return None
            rule['rules'] = [child for child in children if child is not None]
            return rule if rule['rules'] else None
        for field in ('domain', 'domain_suffix'):
            if field not in rule:
                continue
            values = rule[field]
            if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                raise ValueError('原生 domain/domain_suffix 必须为字符串列表')
            kept = []
            for value in values:
                if any(marker in compact(value) for marker in patterns):
                    removed.append(value)
                else:
                    kept.append(value)
            if kept:
                rule[field] = kept
            else:
                rule.pop(field)
        if rule != original:
            if rule.get('invert'):
                raise ValueError('标记过滤不改写 invert 规则，请提供专用配置')
            # 官方 headless 匹配：目的域名/IP 为 OR 组，再与其他条件 AND。
            # 此组删空时必须删除整条规则，不能留下 process/port 等造成扩匹配。
            destination = {'domain', 'domain_suffix', 'domain_keyword', 'domain_regex', 'ip_cidr'}
            supported = destination | {'process_name', 'process_path', 'source_ip_cidr', 'source_port', 'port'}
            if set(original) - supported:
                raise ValueError('含标记的原生规则具有未审核的条件，请提供专用配置')
            if not any(rule.get(field) for field in destination):
                return None
        return rule

    result = deepcopy(data)
    result['rules'] = [out for rule in result['rules'] if (out := visit(rule)) is not None]
    return result, removed

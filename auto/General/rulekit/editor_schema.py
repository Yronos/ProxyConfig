"""从实际任务字段生成编辑器 JSON Schema；不参与规则构建。"""
from .schema import FIELDS


def optional(schema):
    # tasks.section 允许具名可选字段为 null 或空字符串；false、[] 仍按实际类型校验。
    return {'anyOf': [schema, {'type': 'null'}, {'const': ''}]}


def task_schema():
    sections = ('task', 'source', 'task_filter', 'remove', 'add', 'task_convert', 'cidr', 'regional', 'filter')
    objects = {
        ('task', 'filter'): 'task_filter', ('task', 'remove'): 'remove', ('task', 'add'): 'add',
        ('task', 'convert'): 'task_convert', ('task', 'cidr'): 'cidr', ('task', 'regional'): 'regional',
        ('task_convert', 'filter'): 'filter',
    }
    enums = {'exact_match': ['value', 'line'], 'coverage_scope': ['domains', 'all'],
             'mode': ['exact', 'covered', 'uncovered', 'suffix_allow', 'suffix_deny', 'regional'],
             'format': ['rules', 'domainset', 'cidr', 'auto'], 'operation': ['difference', 'intersection']}
    definitions = {}
    for kind in sections:
        properties, required = {}, []
        for name, (typ, default, meaning) in FIELDS[kind].items():
            node = {'type': typ}
            if typ == 'string':
                node['pattern'] = r'\S'
            if name in enums:
                node['enum'] = enums[name]
            if name == 'threshold':
                node['minimum'] = 1
            if typ == 'array':
                node['items'] = {'type': 'string'}
            if kind == 'task' and name in {'sources', 'references'}:
                node['items'] = {'$ref': '#/definitions/source'}
                if name == 'sources':
                    node['minItems'] = 1
            if name == 'remove_keys':
                node['items'] = {'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': {'type': 'string'}}
            if (kind, name) in objects:
                node = {'$ref': '#/definitions/' + objects[kind, name]}
            if kind == 'task_convert' and name == 'outputs':
                node = {'type': 'object', 'additionalProperties': False,
                        'properties': {app: optional({'type': 'string', 'pattern': r'\S'})
                                       for app in ('mihomo', 'sing-box')}}
            if kind == 'source' and name == 'url':
                node['pattern'] = r'^https?://'
            if default.startswith('必填'):
                required.append(name)
            else:
                node = optional(node)
            properties[name] = {**node, 'description': meaning + ' 默认：' + default + '。'}
        properties['description'] = optional({'type': 'string'})
        definitions[kind] = {'type': 'object', 'additionalProperties': False, 'properties': properties}
        if required:
            definitions[kind]['required'] = required
    # 未选择的来源字段可保留空值；同一输入不能同时填写 path、url 和 job。
    definitions['source']['oneOf'] = [
        {'required': [selected], 'properties': {
            key: {'type': 'string', 'pattern': r'\S'} if key == selected else {'enum': [None, '']}
            for key in ('path', 'url', 'job')}} for selected in ('path', 'url', 'job')]
    return {'$schema': 'http://json-schema.org/draft-07/schema#',
            '$comment': '由 tools/config_reference.py 生成；编辑字段定义后重新生成，不要手改。',
            'title': 'ProxyConfig Rulekit 单文件任务',
            'description': '统一 YAML 任务的编辑器类型检查与中文字段提示；依赖、路径和条件必填仍由构建器校验。',
            '$ref': '#/definitions/task', 'definitions': definitions}

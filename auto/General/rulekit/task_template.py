"""任务字段和旁注来自实际 schema；用于生成可直接编辑的 YAML 模板。"""
from .schema import FIELDS


def render_task(value):
    import yaml

    def block(mapping, indent=0):
        text = yaml.safe_dump(mapping, allow_unicode=True, sort_keys=False, width=120)
        # null 是有效的空配置；显示成 key: 更便于继续填写。
        text = '\n'.join(line[:-5] if line.endswith(': null') else line for line in text.splitlines())
        return [' ' * indent + line for line in text.splitlines()]

    def annotated(mapping, kind, indent=0):
        lines = []
        for key, (_, default, meaning) in FIELDS[kind].items():
            lines.append(' ' * indent + f'# {meaning} 默认：{default}。')
            lines.extend(block({key: mapping.get(key)}, indent))
        return lines

    lines = ['# 一个任务一份文件。id 和 sources 必填；其他可选字段留空、null、空字符串与省略表示使用默认值。',
             '# [] 表示空列表；false 是明确关闭。规则字符串建议用单引号，保留反斜杠和 #。',
             '# 输入 path 相对仓库根；输出路径相对隔离构建目录，正式发布使用 rules/ 前缀。', '']
    if value.get('description'):
        lines.extend(block({'description': value['description']}))
    for key, (_, default, meaning) in FIELDS['task'].items():
        lines += ['', f'# {meaning} 默认：{default}。']
        item = value.get(key)
        if key in {'sources', 'references'} and item:
            lines.append(key + ':')
            for source in item:
                # 输入位置三选一，其余保留可编辑的空字段及说明。
                source_lines = annotated(source, 'source', 4)
                lines.append('  - # 一个输入源：path / url / job 只填写其中一个。')
                lines.extend(source_lines)
        elif key in {'filter', 'remove', 'add', 'convert'}:
            lines.append(key + ':')
            kind = {'filter': 'task_filter', 'convert': 'task_convert'}.get(key, key)
            mapping = item or {}
            if key == 'convert':
                mapping = {**mapping, 'outputs': {app: mapping.get('outputs', {}).get(app) for app in ('mihomo', 'sing-box')}}
            lines += annotated(mapping, kind, 2)
        elif key in {'cidr', 'regional'} and item:
            lines.append(key + ':')
            lines += annotated(item, key, 2)
        else:
            lines += block({key: item})
    return '\n'.join(lines).lstrip('\n') + '\n'

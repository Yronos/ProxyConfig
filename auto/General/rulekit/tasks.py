"""统一 YAML 任务：空选项归一化后接入现有过滤和转换引擎。"""
from .config_io import read_config
from .schema import FIELDS, fields

REMOVE_FIELDS = {'rules': 'remove', 'types': 'drop_types', 'contains': 'remove_contains',
                 'markers': 'remove_markers', 'coverage': 'remove_coverage'}


def section(value, kind, label):
    if value is None or value == '':
        value = {}
    if not isinstance(value, dict):
        raise ValueError(f'{label}: 必须是对象或留空')
    unknown = set(value) - set(FIELDS[kind]) - {'description'}
    if unknown:
        raise ValueError(f'{label}: 未知字段 {sorted(unknown)}')
    # 只忽略具名字段的空值；false、0、[] 都保留，不吞掉列表里的拼写错误。
    result = {key: item for key, item in value.items() if item is not None and item != ''}
    fields(result, kind, label)
    return {key: item for key, item in result.items() if key != 'description'}


def task(value, label):
    from .config import validate_source
    value = section(value, 'task', label)
    if not value['sources']:
        raise ValueError(f'{label}.sources: 至少填写一个输入源')
    job = {key: value[key] for key in ('id', 'enabled', 'output') if key in value}
    for name in ('sources', 'references'):
        job[name] = [section(item, 'source', f'{label}.{name}[{index}]')
                     for index, item in enumerate(value.get(name, []))]
        for source in job[name]:
            validate_source(source)
    # 所有新任务均由 convert.outputs 显式决定转换，空段不会生成隐式输出。
    job['targets'] = []
    policy = section(value.get('filter'), 'task_filter', label + '.filter')
    remove = section(value.get('remove'), 'remove', label + '.remove')
    policy.update({REMOVE_FIELDS[key]: item for key, item in remove.items()})
    add = section(value.get('add'), 'add', label + '.add')
    if 'rules' in add:
        policy['add'] = add['rules']
    if 'overrides_exclude' in add:
        policy['add_overrides_exclude'] = add['overrides_exclude']
    cidr = section(value.get('cidr'), 'cidr', label + '.cidr')
    regional = section(value.get('regional'), 'regional', label + '.regional')
    if cidr and regional:
        raise ValueError(f'{label}: cidr 与 regional 不能同时启用')
    if cidr:
        if 'operation' not in cidr or not job['references']:
            raise ValueError(f'{label}: cidr 必须指定 operation 和非空 references')
        job.update(kind='cidr', **cidr)
    if regional:
        if set(policy) & (set(regional) | {'mode'}):
            raise ValueError(f'{label}: regional 与 filter 重复定义模式或预设')
        policy.update(mode='regional', **regional)
    job['filter'] = policy
    convert = section(value.get('convert'), 'task_convert', label + '.convert')
    convert_filter = section(convert.get('filter'), 'filter', label + '.convert.filter')
    outputs = convert.get('outputs', {})
    if set(outputs) - {'mihomo', 'sing-box'}:
        raise ValueError(f'{label}.convert.outputs: 仅支持 mihomo、sing-box')
    outputs = {app: path for app, path in outputs.items() if path is not None and path != ''}
    conversion = None
    if outputs:
        conversion = {'source': {'job': job['id']}, 'outputs': outputs, 'local': convert.get('local', False)}
        if 'output' in job:
            conversion['local_source'] = {'path': job['output'], 'format': 'cidr' if cidr else 'rules'}
        if convert_filter:
            conversion['filter'] = convert_filter
    elif convert_filter or convert.get('local'):
        raise ValueError(f'{label}.convert: 填写了操作但未指定任何 outputs')
    return job, conversion


def load_tasks(config, base):
    from .config import discover
    jobs, conversions = [], []
    files = sorted(set(discover(base, config.get('task_dirs', []), '*.yaml'))
                   | set(discover(base, config.get('task_dirs', []), '*.yml')))
    entries = [(str(path), read_config(path)) for path in files]
    entries += [(f'tasks[{index}]', value) for index, value in enumerate(config.get('tasks', []))]
    for label, value in entries:
        job, conversion = task(value, label)
        jobs.append(job)
        if conversion:
            conversions.append(conversion)
    return jobs, conversions

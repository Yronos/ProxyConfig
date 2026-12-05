"""确定性的规则统计目录；复用构建计数，不重新扫描规则或解析二进制。"""
from collections import defaultdict
from html import escape
from pathlib import PurePosixPath
import posixpath
from urllib.parse import quote


def count_sing_box(data):
    """统计匹配值，不把 JSON 分组数或 logical 包装数当作规则数量。"""
    def count(rule):
        total = 0
        for field, value in rule.items():
            if field == 'rules':
                total += sum(count(child) for child in value)
            elif field not in {'type', 'mode', 'invert'}:
                total += len(value) if isinstance(value, list) else 1
        return total
    return sum(count(rule) for rule in data['rules'])


def cell(value):
    return escape(' '.join(str(value).split()), quote=False).replace('|', '&#124;').replace('`', '&#96;').replace('[', '&#91;').replace(']', '&#93;')


def link(label, target, catalog):
    relative = posixpath.relpath(target, posixpath.dirname(catalog))
    return f'[{cell(label)}]({quote(relative, safe="/.-_")})'


def summary(rows):
    return {'rule_sets': len(rows), 'rules': sum(row['count'] for row in rows),
            'skipped': sum(row.get('skipped', 0) for row in rows),
            'removed': sum(row.get('removed') or 0 for row in rows),
            'removed_unknown': sum(row.get('removed') is None for row in rows)}


def removed_total(stats):
    return ('≥ ' if stats['removed_unknown'] else '') + f"{stats['removed']:,}"


def table(rows, catalog, *, text=False):
    lines = ['| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED | FILES |',
             '| --- | --- | ---: | ---: | ---: | --- |']
    for row in sorted(rows, key=lambda item: item['name']):
        name = link(row['name'], row['primary'], catalog)
        files = ' / '.join(link(label, path, catalog) for label, path in row['files'])
        skipped = '—' if text else f"{row['skipped']:,}"
        removed = '—' if row.get('removed') is None else f"{row['removed']:,}"
        lines.append(f"| {name} | {cell(row['description'])} | {row['count']:,} | {removed} | {skipped} | {files} |")
    return lines


def render_catalogs(report, config, written):
    """返回 Markdown 产物和摘要；只列本轮真实产物，partial/local 不冒充全量。"""
    documents, summaries = {}, {}
    grouped = defaultdict(list)
    for item in report['artifacts']:
        if not item.get('alias_of'):
            grouped[(item['app'], item['base'])].append(item)
    descriptions = {(app, base): '任务 ' + conversion['source']['job']
                    for conversion in config.get('conversions', []) if conversion['source'].get('job')
                    for app, base in conversion['outputs'].items()}
    client_rows = defaultdict(list)
    for (app, base), artifacts in sorted(grouped.items()):
        # classical 完整文件和 domain/ipcidr 子集归入同一行，只计完整文件一次。
        complete = next(item for item in artifacts if not item.get('subset'))
        description = descriptions.get((app, base), '规则转换')
        if '/sukka/' in base:
            description = 'Sukka 原生导入' if complete.get('native') else 'Sukka 上游转换'
        elif complete.get('native'):
            description = '手写原生规则'
        if complete.get('behavior'):
            description += '；' + complete['behavior']
        if any(item.get('subset') for item in artifacts):
            description += '；含子集，规则数按完整 YAML'
        files = []
        for item in sorted(artifacts, key=lambda item: (bool(item.get('subset')), item['path'])):
            suffix = PurePosixPath(item['path']).suffix.lstrip('.').upper()
            detail = ' ' + item.get('behavior', '') if app == 'mihomo' else ''
            if item.get('subset'):
                detail += f" 子集 {item['rule_count']:,}"
            elif any(other.get('subset') for other in artifacts):
                detail += ' 完整'
            files.append((suffix + detail, item['path']))
            if item.get('compiled') and item.get('binary') in written:
                binary = item['binary']
                files.append((PurePosixPath(binary).suffix.lstrip('.').upper() + detail, binary))
        snapshot = base + '.txt'
        if snapshot in report.get('snapshots', []) and snapshot in written:
            files.append(('原始 TXT', snapshot))
        prefix = f'rules/{app}/'
        if complete.get('native'):
            removed = report.get('native_filter', {}).get(complete['path'], {}).get('removed',
                      None if '/sukka/' in base else 0)
        else:
            removed = report.get('filtering', {}).get(base, {}).get('removed')
        client_rows[app].append({'name': base.removeprefix(prefix), 'primary': complete['path'],
                                 'description': description, 'count': complete['rule_count'],
                                 'removed': removed, 'skipped': len(report.get('unsupported', {}).get(base, [])), 'files': files})

    for app, rows in sorted(client_rows.items()):
        catalog = f'rules/{app}/catalog.md'
        stats = summaries[catalog] = summary(rows)
        unit = '匹配值' if app == 'sing-box' else '规则'
        lines = [f'# {app} Routing Rule Sets', '',
                 f"共 {stats['rule_sets']:,} 个规则集，{stats['rules']:,} 条{unit}，主动剔除 {removed_total(stats)} 条，转换跳过 {stats['skipped']:,} 条。", '',
                 '统计仅包含本轮构建产物；不同规则集之间未全局去重。', '',
                 'REMOVED 统计当前任务及转换过滤的主动剔除，包含类型、精确/覆盖/包含匹配、国家变体和标记清理；'
                 '不含去重、覆盖合并或依赖任务已完成的筛选。SKIPPED 仅指无法转换的源规则。', '',
                 'CIDR 集合运算、只读取已有产物的 local 预览或缺少筛选记录时，REMOVED 显示 —；汇总 ≥ 仅累计已知项。', '']
        if app == 'sing-box':
            lines += ['RULES 按 JSON 中各匹配字段的值计数，递归统计逻辑子规则；不计算 type/mode/invert，'
                      '不按顶层 rules 对象数计数，也不展开或改变 AND/OR 语义。JSON/SRS 只计一次。', '']
        else:
            lines += ['RULES 按完整 YAML 的 payload 条目计数；YAML/MRS 以及 domain/ipcidr 子集不重复累计。'
                      'NAME 链接指向完整 YAML，FILES 标明各文件的 behavior 与子集数量。', '']
        lines += table(rows, catalog)
        aliases = defaultdict(list)
        for destination, source in sorted(report.get('aliases', {}).items()):
            if destination.startswith(f'rules/{app}/') and destination in written:
                aliases[str(PurePosixPath(destination).with_suffix(''))].append((destination, source))
        if aliases:
            lines += ['', '## 兼容地址', '', '这些地址复制已有产物，不计入上方规则集数和规则总数。', '',
                      '| NAME | FILES | SOURCE |', '| --- | --- | --- |']
            for base, items in sorted(aliases.items()):
                destinations = ' / '.join(link(PurePosixPath(dst).suffix[1:].upper(), dst, catalog) for dst, _ in items)
                sources = ' / '.join(link(src.removeprefix(f'rules/{app}/'), src, catalog) for _, src in items)
                lines.append(f"| {cell(base.removeprefix(f'rules/{app}/'))} | {destinations} | {sources} |")
        documents[catalog] = '\n'.join([*lines, ''])

    text_rows = []
    for ident, stats in report.get('jobs', {}).items():
        job = config['jobs'][ident]
        path = job.get('output')
        if not path:
            continue
        outputs = [(path, stats['output'])]
        if job.get('kind') == 'cidr' and job.get('split_ipv6', True):
            base = str(PurePosixPath(path).with_suffix(''))
            outputs = [(base + suffix, stats.get('types', {}).get(kind, 0))
                       for kind, suffix in [('IP-CIDR', '.txt'), ('IP-CIDR6', '_ipv6.txt')]]
        for name, count in outputs:
            if name not in written or not name.startswith('rules/') or name.startswith(('rules/Anywhere/', 'rules/GeoIP/')):
                continue
            text_rows.append({'name': name.removeprefix('rules/'), 'primary': name,
                              'description': '任务 ' + ident, 'count': count,
                              'removed': stats.get('removed'),
                              'files': [(PurePosixPath(name).suffix[1:].upper(), name)]})
    if not text_rows and not client_rows:
        return documents, summaries
    catalog = 'rules/catalog.md'
    stats = summaries[catalog] = summary(text_rows)
    lines = ['# Routing Rule Sets', '', '通用规则构建的统计入口，与各客户端 catalog 使用统一表格。', '',
             '仅统计本轮构建实际生成的内容；local 或 --jobs 预览不代表完整仓库。', '']
    if client_rows:
        lines += ['| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED |', '| --- | --- | ---: | ---: | ---: |']
        for app in sorted(client_rows):
            target = f'rules/{app}/catalog.md'
            values = summaries[target]
            unit = '匹配值' if app == 'sing-box' else '规则'
            lines.append(f"| {link(app, target, catalog)} | {values['rule_sets']:,} 个规则集，按{unit}计数 | "
                         f"{values['rules']:,} | {removed_total(values)} | {values['skipped']:,} |")
        lines.append('')
    lines += ['## 文本规则', '', f"共 {stats['rule_sets']:,} 个文本规则文件，{stats['rules']:,} 条规则，主动剔除 {removed_total(stats)} 条。", '',
              '同一内容的不同客户端版本、依赖中间文件会分别列出，数量不代表全局去重后的规则数。'
              '原始上游快照不计入此表；REMOVED 仅统计当前任务的主动筛选，不含去重、覆盖合并及依赖任务筛选，文本 SKIPPED 为 —。', '',
              'CIDR 集合运算无法按网段条数计算剔除数量，REMOVED 显示 —；汇总 ≥ 仅累计已知项。详细统计见 build-report.json。', '']
    lines += table(text_rows, catalog, text=True)
    lines += ['', '## 独立构建', '',
              '- [Anywhere catalog](Anywhere/catalog.md)：由 Anywhere 工作流维护。',
              '- [GeoIP 统计](GeoIP/README.md)：保持原有生成与展示形式。', '']
    documents[catalog] = '\n'.join(lines)
    return documents, summaries

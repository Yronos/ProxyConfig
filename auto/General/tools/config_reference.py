"""从校验字段生成中文参数表和编辑器 schema；CI --check 防止说明漂移。"""
import argparse
import json
from pathlib import Path
import sys

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.schema import FIELDS
from rulekit.editor_schema import task_schema


def render():
    lines = ['# YAML 配置参数参考', '',
             '> 由 `python auto/General/tools/config_reference.py` 生成，CI 使用 `--check` 核对。', '',
             '日常只编辑 `config/tasks/<名称>.yaml`。纯转换与过滤后转换使用同一套字段；国家变体任务位于 `config/regional/`，字段结构相同。GeoIP 继续由独立工作流构建。', '',
             '复制完整模板 `examples/task-template.yaml` 即可开始。每个任务必须有非空 id 和 sources；任务内其他具名可选字段允许省略、留空、写 null 或空字符串。全局 pipeline 和辅助配置仍按各自字段类型填写，省略可选字段使用默认值，不统一接受 null。', '',
             '| 写法 | 行为 |', '| --- | --- |',
             '| `remove:` / `remove: null` / `remove: {}` | 不做显式删除 |',
             '| `remove: {types: []}` | 不禁止任何类型 |',
             '| `merge_covered: false` | 明确不合并，不会被当成空值 |',
             '| `convert: {outputs: {mihomo: null}}` | 不生成 mihomo 输出 |',
             '| `id:` / `sources: []` | 必填项缺失，会报错 |',
             '| `filtter:` / `sort: "false"` | 拼错字段或类型错误，会报错；空值不会掩盖拼写错误 |', '',
             '空段不改变默认行为：即使 filter 留空，仍精确去重；references 非空时默认 mode=exact 会执行精确剔除。输出为空不写 LIST/TXT；convert.outputs 为空不做客户端转换。两者都空仍可作为其他任务的内存依赖。', '',
             '路径：task_dirs 和全局 *_file 相对 pipeline.yaml；sources.path 相对仓库根；output 与 convert.outputs 相对隔离构建目录。输入必须选择 path/url/job 中的一项，其他可留空。正式发布路径使用 rules/ 前缀。', '',
             r"规则字符串建议加单引号，例如 `'USER-AGENT,Prime%20Video*'`、`'URL-REGEX,^https://a\.test/'`。单引号里的反斜杠不需要加倍；包含单引号时写两个单引号。数组用 `-` 分行；不要在空数组中放空的 `-` 占位。", '',
             'true/false 是布尔值；on/off/yes/no 和日期按字符串读取。重复 YAML 字段和非数据标签会报错；不支持 YAML `<<` 合并键，请使用明确字段或 preset。', '',
             '完整例子、执行命令和预期结果见 [使用步骤](USAGE.md) 与 [场景示例](../examples/README.md)。', '']
    public = [('task', '任务顶层'), ('source', 'sources / references 的每项'),
              ('task_filter', 'filter'), ('remove', 'remove'), ('add', 'add'),
              ('task_convert', 'convert'), ('cidr', 'cidr'), ('regional', 'regional'),
              ('pipeline', 'pipeline.yaml'), ('network', 'pipeline.network'),
              ('incremental', 'pipeline.incremental'), ('manual', 'pipeline.manual'),
              ('upstream', 'pipeline.upstream'), ('snapshot', 'pipeline.snapshots'),
              ('compatibility', 'compatibility.yaml'), ('retired', 'compatibility.retired'),
              ('unsupported_entry', 'unsupported.yaml 的每项'), ('compiler', 'compilers.yaml 的每个客户端')]
    for kind, title in public:
        default_label = '留空/省略时的默认值' if kind in {'task', 'source', 'task_filter', 'remove', 'add', 'task_convert', 'cidr', 'regional'} else '省略时的默认值'
        lines += [f'## {title}', '', f'| 字段 | 类型 | {default_label} | 含义与约束 |', '| --- | --- | --- | --- |']
        for key, (typ, default, meaning) in FIELDS[kind].items():
            if kind == 'pipeline' and key in {'recipe_dirs', 'conversion_dirs', 'jobs', 'job_files', 'conversions'}:
                continue
            lines.append(f'| `{key}` | {typ} | {default} | {meaning.replace("|", " / ")} |')
        lines.append('')
    lines += ['## 完整执行顺序', '',
              '1. 合并 sources，按 exact_match 选择去重方式；按 remove.types 剔除整类规则。',
              '2. 应用 references、filter.coverage 与 remove 的精确/覆盖/文本排除。',
              '3. 如启用 regional，执行地区变体统计；再执行 suffix_to_domain 改写。',
              '4. 追加 add.rules，类型禁令仍有效；overrides_exclude 默认 true，可恢复普通排除。',
              '5. 最终去重；merge_covered 默认 false；sort 默认 false。',
              '6. 有 output 则写文本；有 convert.outputs 则转换/按 CLI 参数编译。', '',
              'CIDR 是例外处理阶段：先对 sources/references 做 difference 或 intersection，再执行相同公共过滤、追加及转换；references 不重复作为普通文本删除名单。', '',
              '## 覆盖和严格删除的边界', '',
              '- exact_match=line 按完整有效行删除，区分大小写、逗号空格和尾字段，仍忽略 BOM、首尾空白及注释。迁移的旧任务默认 value，保持旧产物；新增模板显式使用 line。',
              '- DOMAIN-SUFFIX 按标签边界覆盖 DOMAIN / DOMAIN-SUFFIX；example.com 不覆盖 badexample.com。',
              '- DOMAIN-KEYWORD 可覆盖值包含关键词的 DOMAIN / DOMAIN-SUFFIX；关键词之间目前只判断相等。',
              '- coverage_scope=all 增加单个 CIDR 完整覆盖与其他类型等值匹配，不推断通配符、正则、GEOIP/ASN 的跨类型包含关系。',
              '- preserve_source 只控制 LIST 原行保留，客户端格式转换仍受目标支持范围限制。', '',
              '## 高级接口与旧格式兼容', '',
              'Python API 与 convert.filter、upstream.filter 使用下表内联字段。日常任务统一使用上面的 filter/remove/add，不需要第二套文件。历史 version=2 JSON 读取能力保留用于兼容回归；默认只发现当前 YAML 任务，旧配置需从 Git 历史查阅。', '',
              '| 内联/API 字段 | 类型 | 默认 | 含义 |', '| --- | --- | --- | --- |']
    for key, (typ, default, meaning) in FIELDS['filter'].items():
        lines.append(f'| `{key}` | {typ} | {default} | {meaning.replace("|", " / ")} |')
    lines += ['', '未知字段、错误类型、缺少必填项、输出冲突和依赖循环在构建前报错。空配置只放宽可选字段；不把错误吞掉。', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    outputs = {GENERAL / 'docs/CONFIGURATION.md': render(),
               GENERAL / 'schemas/task.schema.json': json.dumps(task_schema(), ensure_ascii=False, indent=2) + '\n'}
    for target, text in outputs.items():
        if args.check:
            if not target.is_file() or target.read_text(encoding='utf-8') != text:
                raise SystemExit(f'{target.name} 过期，请运行 python auto/General/tools/config_reference.py')
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding='utf-8', newline='\n')
    if args.check:
        print('Configuration reference and editor schema are up to date.')


if __name__ == '__main__':
    main()

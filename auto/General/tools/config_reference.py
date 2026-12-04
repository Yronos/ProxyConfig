"""从实际校验字段生成参数表；CI --check 防止实现与文档漂移。"""
import argparse
from pathlib import Path
import sys

GENERAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERAL))
from rulekit.schema import FIELDS


def render():
    lines = ['# 配置参数完整参考', '',
             '> 此文件由 `python auto/General/tools/config_reference.py` 生成。修改字段请同步 schema.py；CI 使用 --check 核对。', '',
             '所有 JSON 对象可写 `description`（字符串，默认省略），仅作说明。未知字段会报错，不会静默忽略。', '',
             '路径规则：recipe_dirs、conversion_dirs、policy_file、job_files、compatibility_file、unsupported_file 相对主配置文件；输入 path、下载/计算缓存相对仓库根；产物 output 相对隔离输出目录。路径不能越界。', '',
             '配方只要求 job.json，其余四个文件按需创建。source 的 url/path/job 必须三选一；JSON 字符串里的反斜杠写作 `\\\\`。', '',
             '数组中规则、后缀、类型与路径元素均使用字符串；sources/references、jobs、manual、snapshots 等数组使用对应表的对象。', '',
             '过滤顺序与增删优先级见 [公共接口](API.md)；每种用法的完整可运行输入、配置、命令、预期结果见 [examples](../examples/README.md)。', '',
             '配方 filter.json 不允许增删字段：drop_types/remove/remove_coverage/remove_contains/remove_markers/add 请分别写 remove.json 或 add.json。独立转换的 filter 使用内联字段。', '']
    for kind, entries in FIELDS.items():
        lines += [f'## {kind}', '', '| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |', '| --- | --- | --- | --- |']
        for key, (typ, default, meaning) in entries.items():
            lines.append(f'| `{key}` | {typ} | {default} | {meaning.replace("|", " / ")} |')
        lines.append('')
    lines += ['## 模式细节与优先级', '',
              '- `exact`：默认 exact_match=value，references 中类型和值相同的规则被排除；line 则匹配完整有效源行，区分全部选项、大小写和策略字段。普通去重包含有效选项，line 模式按原行去重。',
              '- `covered/uncovered`：默认 coverage_scope=domains 支持 DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD；all 增加 IP 子网完整覆盖与其他类型精确匹配，不推断任意正则间的包含关系。DOMAIN 不覆盖 DOMAIN-SUFFIX。',
              '- `suffix_allow/suffix_deny`：对规则 value 作后缀匹配；建议用于域名输入。后缀有标签边界，example.com 不匹配 badexample.com。',
              '- `regional`：统计同名主域的不同区域变体，达到 threshold 时剔除区域变体；通用与特殊用途后缀按配置保留。',
              '- `add.overrides_exclude=true` 可恢复普通排除的项，但不能恢复 remove.types 禁止的类型；追加项不会再次进入区域统计和类型改写。',
              '- 默认只精确去重，merge_covered=false；显式启用后才移除已有后缀或网段完整覆盖的规则，不创建更宽规则。',
              '- 配方 filter 的 preset 先展开，再由该配方字段覆盖；job.filter 与同目录文件重复定义字段会报错。',
              '- 全局 targets/--target 限制启用的适配器。convert.outputs 覆盖该源的默认输出映射；没有显式映射时按 job.output 自动推导客户端路径。',
              '- 各路径文件名区分大小写；输出基础路径不含 .yaml/.json/.mrs/.srs，适配器自动生成扩展名。', '',
              '## 错误处理', '',
              '配置错误在下载前失败；必要来源失败不使用过期缓存冒充成功；无有效规则须显式 allow_empty。缓存缺失或损坏只影响速度，会重新计算。编译失败保留上一轮完整隔离产物。', '',
              '当前配置不提供全局类型删除，也不支持任意脚本路径、eval 或自定义 shell 命令。新增应用使用现有公共能力时只需 JSON；新增算法才需要实现公共方法和相应回归样例。', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    target = GENERAL / 'docs/CONFIGURATION.md'
    text = render()
    if args.check:
        if not target.is_file() or target.read_text(encoding='utf-8') != text:
            raise SystemExit('参数文档过期，请运行 python auto/General/tools/config_reference.py')
        print('Configuration reference is up to date.')
    else:
        target.parent.mkdir(exist_ok=True)
        target.write_text(text, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()

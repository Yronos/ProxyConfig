# 公共 Python 方法

从仓库根目录运行 Python 时可直接导入 `auto.General.rulekit.api`；无需导入任何旧脚本。CLI 与这些接口复用同一套实现。

```python
from auto.General.rulekit.api import filter_text, convert_rules, render_list

rules, stats = filter_text(
    "DOMAIN,video.test\nUSER-AGENT,Prime%20Video*",
    {"drop_types": ["USER-AGENT"]},
)
print(render_list(rules))
artifacts, unsupported = convert_rules(rules, "sing-box")
assert not unsupported
print(artifacts[0]["content"])
```

得到一条 `DOMAIN,video.test` 和对应 JSON。接口不下载、不保存文件、不自动提交；需要何种 I/O 由调用者决定。`cidr_operate` 是例外：它调用独立 Node.js 工具完成集合运算。

| 接口 | 参数 | 返回值 / 行为 |
| --- | --- | --- |
| `Rule(kind, value, options=(), original=None)` | 类型、值、选项元组、可选原行 | 不可变规则；`key` 为类型和值，`render()` 输出规范化文本；original 供严格源行匹配，不参与普通等价比较 |
| `parse(text, format="rules")` | 文本；rules/domainset/cidr/auto | `list[Rule]`；错误包含行号；保留正则、进程路径大小写 |
| `unique(rules, *, exact_line=False)` | 规则列表 | 默认按类型、值、有效选项去重；true 按完整原行去重，保留首次出现的顺序 |
| `drop_rule_types(rules, types)` | 规则与类型字符串列表；支持 `*` | `(保留规则, 各类型删除数量)` |
| `SuffixIndex(suffixes)` | 域名后缀列表 | 重复使用 `.covers(domain)`，按标签边界匹配 |
| `Coverage(rules, scope="domains")` | 参照规则列表、domains/all | `.covers(rule)` 默认域名覆盖；all 增加完整 IP 子网覆盖和其他类型精确匹配 |
| `RuleSelector(policy, references=())` | 选择策略、参照规则 | 可调用对象 `selector(rule)` 返回是否保留；索引只建立一次 |
| `select_rules(rules, policy, references=())` | 同上 | 只运行选择条件；不执行追加、类型删除或区域统计 |
| `regional(rules, policy)` | 规则与完整区域策略 | 区域变体过滤后的列表 |
| `merge_covered(rules)` | 已去重规则 | `(保留规则, 合并掉的数量)`；只移除被现有后缀/网段完整覆盖的项，默认 apply 不启用 |
| `apply(rules, policy, references=())` | 已解析规则、完整策略、参照 | `(结果规则, 统计)`；完整公共过滤流程 |
| `filter_text(text, policy=None, *, format="rules", references="", reference_format="rules")` | 文本输入与参照、格式、策略 | 先 parse 再 apply，返回同上 |
| `cidr_operate(rules, references, operation)` | IP 规则、参照、difference/intersection | IP 规则列表；忽略非 IP；依赖 Node.js 和隔离 npm 包 |
| `convert_rules(rules, target)` | 规则列表、mihomo/sing-box | `(产物描述列表, 不支持的完整规则列表)`；无隐式过滤或编译 |
| `render_list(rules, *, preserve_source=False)` | 规则列表、是否保留源行 | 带稳定来源说明的 LIST；true 使用 original，改写后的项没有 original 时使用新文本 |

## 过滤顺序

1. 解析策略中的 add/remove/coverage 文本。
2. 输入按类型、值、选项去重；exact_match=line 时按有效源行去重。
3. 删除禁止类型。
4. remove_coverage 覆盖排除、精确、包含、标记排除，再按覆盖或后缀模式选择。
5. regional 模式执行区域统计过滤。
6. suffix_to_domain 改写，再检查改写后是否属于禁止类型。
7. 处理追加。禁止类型总是被删除；`add_overrides_exclude=false` 时追加也经过第 4 步条件。
8. 最终去重；仅 `merge_covered=true` 时再做覆盖合并，默认关闭；仅 `sort=true` 时排序。

追加不重新进入 regional 或 suffix_to_domain。准确保留此顺序，避免同一配置在不同入口下产生不同结果。

策略字段见 [配置参考 filter 表](CONFIGURATION.md#高级接口与旧格式兼容)。API/内联策略使用 `drop_types`，YAML 任务使用 `remove.types`。

完整文件精确删除、覆盖提取和明确规则删除见 [file-filtering 示例](../examples/file-filtering/README.md)。`exact_match=line` 区分原行大小写和全部字段，`preserve_source=true` 保留选中源行；注释、BOM 和首尾空白仍在解析时去除。客户端转换依然使用规范化模型，不把原客户端的策略尾字段写入其他客户端格式。

## 返回内容

过滤统计包括 `input`、`duplicates`、`removed`、`added`、`merged`、`output`、`type_removed`、`add_type_removed`、`types`。`added` 是最终去重后、可选覆盖合并前的净增加数量；`merged` 记录可选合并移除数量。类型删除计数独立列出。CIDR 任务另记录 `operation`、`ignored_non_ip` 与 `post_filter`。

转换产物的 `content` 是文本，`suffix` 是扩展名，`compile` 表示该格式是否需要二进制编译。mihomo 还包含 `behavior` 与 `subset`。混合规则可能生成完整 classical YAML 和可编译子集，应使用 provider 报告选择对应格式，不能把子集当成完整规则。

规则不支持等价转换时，调用方必须检查 `unsupported`。正式流水线会将其与明确允许的完整规则逐条核对。

完整离线示例：`python auto/General/examples/run.py`。只使用纯 Python 场景时加 `--no-cidr`。

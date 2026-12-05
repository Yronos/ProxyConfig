# YAML 配置参数参考

> 由 `python auto/General/tools/config_reference.py` 生成，CI 使用 `--check` 核对。

日常只编辑 `config/tasks/<名称>.yaml`。纯转换与过滤后转换使用同一套字段；国家变体任务位于 `config/regional/`，字段结构相同。GeoIP 继续由独立工作流构建。

复制完整模板 `examples/task-template.yaml` 即可开始。每个任务必须有非空 id 和 sources；任务内其他具名可选字段允许省略、留空、写 null 或空字符串。全局 pipeline 和辅助配置仍按各自字段类型填写，省略可选字段使用默认值，不统一接受 null。

| 写法 | 行为 |
| --- | --- |
| `remove:` / `remove: null` / `remove: {}` | 不做显式删除 |
| `remove: {types: []}` | 不禁止任何类型 |
| `merge_covered: false` | 明确不合并，不会被当成空值 |
| `convert: {outputs: {mihomo: null}}` | 不生成 mihomo 输出 |
| `id:` / `sources: []` | 必填项缺失，会报错 |
| `filtter:` / `sort: "false"` | 拼错字段或类型错误，会报错；空值不会掩盖拼写错误 |

空段不改变默认行为：即使 filter 留空，仍精确去重；references 非空时默认 mode=exact 会执行精确剔除。输出为空不写 LIST/TXT；convert.outputs 为空不做客户端转换。两者都空仍可作为其他任务的内存依赖。

路径：task_dirs 和全局 *_file 相对 pipeline.yaml；sources.path 相对仓库根；output 与 convert.outputs 相对隔离构建目录。输入必须选择 path/url/job 中的一项，其他可留空。正式发布路径使用 rules/ 前缀。

规则字符串建议加单引号，例如 `'USER-AGENT,Prime%20Video*'`、`'URL-REGEX,^https://a\.test/'`。单引号里的反斜杠不需要加倍；包含单引号时写两个单引号。数组用 `-` 分行；不要在空数组中放空的 `-` 占位。

true/false 是布尔值；on/off/yes/no 和日期按字符串读取。重复 YAML 字段和非数据标签会报错；不支持 YAML `<<` 合并键，请使用明确字段或 preset。

完整例子、执行命令和预期结果见 [使用步骤](USAGE.md) 与 [场景示例](../examples/README.md)。

## 任务顶层

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `id` | string | 必填 | 唯一任务名；sources.job 和 --jobs 引用此值。 |
| `enabled` | boolean | true | false 不参与默认构建；显式选择或被依赖时仍执行。 |
| `sources` | array | 必填且非空 | 按顺序合并的输入；每项填写 path、url、job 之一。 |
| `references` | array | [] | 参照文件；exact 删除相同行，covered 提取被覆盖项，uncovered 删除被覆盖项；CIDR 用于集合运算。 |
| `output` | string | 不写 LIST/TXT | 可留空；填写则保存处理后的规则文本，含扩展名，相对隔离输出根。纯转换无需中间文件。 |
| `filter` | object | {} | 筛选、去重和改写选项；见 task_filter。留空仍执行精确去重。 |
| `remove` | object | {} | 只影响当前任务的规则/类型/覆盖删除，见 remove。 |
| `add` | object | {} | 只影响当前任务的规则追加，见 add。 |
| `convert` | object | {} | 同一处理结果的客户端输出；留空不转换，见 task_convert。 |
| `cidr` | object | {} | 可选 IP 集合运算，见 cidr；留空走普通规则筛选。 |
| `regional` | object | {} | 国家变体专用设置；留空不启用，与 cidr 互斥。 |

## sources / references 的每项

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `url` | string | 三选一 | HTTP(S) 输入 URL；与 path、job 互斥。 |
| `path` | string | 三选一 | 仓库内路径；full 中若有任务生成该路径，自动引用本轮结果。 |
| `job` | string | 三选一 | 引用任务 ID，自动先执行依赖；不能构成环。 |
| `format` | string | rules | rules / domainset / cidr / auto；job 结果已解析，不再次解析。 |
| `allow_empty` | boolean | false | 允许文本解析后没有规则；不允许 HTTP 空响应或 HTML，也不绕过 CIDR 任务空集检查。 |

## filter

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `preset` | string | 无 | 配置加载时引用 policies.yaml 策略，同名字段覆盖预设；预设不得递归引用。直接 Python API 须传展开后的策略。 |
| `mode` | string | exact | exact 精确剔除参照；covered 只留覆盖项；uncovered 剔除覆盖项；suffix_allow/suffix_deny 按后缀；regional 区域策略。 |
| `exact_match` | string | value | value 按规范化后的类型和值；line 按完整有效源行匹配，保留大小写、逗号空格、全部选项/策略字段差异。忽略首尾空白和注释。用于 references 的 exact 及 remove.rules。 |
| `preserve_source` | boolean | false | 任务 LIST 输出保留选中源行文本；不复制参照行。通常与 exact_match=line 同用。客户端转换仍用规范化规则；手动改写项使用新规则文本。 |
| `coverage` | array | [] | 额外覆盖参照规则字符串，与 references 合并。 |
| `coverage_scope` | string | domains | domains 保持旧域名覆盖语义；all 增加 IP 子网完整覆盖与其他类型精确规则匹配。IP 仅部分交叠不算完整覆盖；不推断两个正则/通配符表达式间的包含关系。 |
| `suffixes` | array | [] | suffix_allow/suffix_deny 的后缀列表，按域名标签边界匹配。 |
| `suffix_to_domain` | array | [] | 将列表中值完全相等的 DOMAIN-SUFFIX 改为 DOMAIN。 |
| `sort` | boolean | false | 最终按 render 文本排序；否则保留先出现的顺序。 |
| `merge_covered` | boolean | false | 可选覆盖合并：在最终去重后删除被现有 DOMAIN-SUFFIX 或更大 CIDR 完整覆盖的项。默认不合并；不创建更宽后缀、不合并关键词/正则、不跨选项或策略尾字段合并。 |

## remove

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `coverage` | array | [] | 删除被这些完整规则覆盖的源项。可与 rules/types 并用，不改变 references 的 mode。覆盖类型范围由 filter.coverage_scope 控制。 |
| `types` | array | [] | 本任务整类删除，类型不区分大小写并识别别名；* 删除所有类型。 |
| `rules` | array | [] | 精确删除的规则字符串；默认按类型和值，filter.exact_match=line 则区分全部字段与大小写。 |
| `contains` | array | [] | 渲染后的规则文本包含任意项则删除，不区分大小写；空白项忽略。 |
| `markers` | array | [] | 规则值的标记删除，匹配前小写并去 -_.；空白项忽略。 |

## add

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `rules` | array | [] | 过滤和改写后追加，最终去重；类型删除对追加同样生效。 |
| `overrides_exclude` | boolean | true | false 使追加项接受普通排除判断；regional 和 suffix_to_domain 不对追加重新运行。 |

## convert

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `outputs` | object | {} | mihomo/sing-box 到输出基础路径的映射，不带扩展名；某客户端留空则不生成该客户端。 |
| `local` | boolean | false | 是否参与 --profile local；有 output 时读取仓库已存在的 output 快照，不重新筛选。无 output 时直接处理自身输入。完整处理请用 full。 |
| `filter` | object | {} | 可选的转换阶段二次过滤，使用 filter 表的 API 字段；通常留空，日常增删统一写任务顶层 filter/remove/add。 |

## cidr

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `operation` | string | 有非空 cidr 时必填 | difference 源减参照；intersection 求交集。可能拆分网段，须提供 references，需 Node.js。 |
| `split_ipv6` | boolean | true | 写出 output 时按 IPv4/IPv6 分成基础名.txt、基础名_ipv6.txt；false 写单个文件。 |

## regional

| 字段 | 类型 | 留空/省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `preset` | string | 无 | 配置加载时引用 policies.yaml 策略，同名字段覆盖预设；预设不得递归引用。直接 Python API 须传展开后的策略。 |
| `threshold` | integer | 5 | regional 的不同区域域名数量阈值，至少 1；重复行不增加计数。 |
| `regional_tlds` | array | regional 必填 | 区域顶级域名列表。 |
| `second_level_indicators` | array | regional 必填 | co、com 等二级域名标识。 |
| `special_purpose_cctlds` | array | regional 必填 | io 等不按普通区域变体剔除的后缀。 |
| `generic_tlds` | array | regional 必填 | com 等通用后缀。 |

## pipeline.yaml

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `version` | integer | 必填：3 | 3 为统一 YAML 任务；2 只供旧 JSON 配置兼容。 |
| `output_root` | string | 必填 | 隔离输出目录，相对仓库根目录；不能覆盖 rules 或源代码。 |
| `cache_dir` | string | 必填 | 下载缓存目录，相对仓库根目录。 |
| `workers` | integer | 6 | 下载线程数 1..32；编译线程数最多 4。 |
| `targets` | array | [] | 目标客户端：mihomo、sing-box；命令行 --target 可覆盖。 |
| `unsupported` | string | report | report 记录转换遗漏；error 拒绝未在 unsupported_file 允许的遗漏。发布始终拒绝未审核遗漏。 |
| `network` | object | {} | 网络策略，见 network 表。 |
| `incremental` | object | {} | 计算/编译缓存，见 incremental 表。 |
| `policy_file` | string | 不加载 | 相对本配置的策略预设 YAML；对象键为 preset 名称。 |
| `compatibility_file` | string | 不加载 | 相对本配置的兼容映射文件。 |
| `unsupported_file` | string | 不加载 | 相对本配置的逐条转换例外文件。 |
| `manual` | array | [] | 手写原生客户端文件入口，见 manual 表。 |
| `upstream` | object | {} | 键为 mihomo/sing-box，仅 --sukka-dir 指定时导入，见 upstream 表。 |
| `snapshots` | array | [] | 完整 full 构建的原始文本快照，见 snapshot 表。 |
| `task_dirs` | array | [] | 相对 pipeline.yaml 的目录列表，递归读取单文件任务 *.yaml/*.yml；普通任务与纯转换共用。 |
| `tasks` | array | [] | 可选的内联单文件任务对象数组，与 task_dirs 使用完全相同字段。 |

## pipeline.network

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `timeout` | number | 30 | 单次请求超时秒数，必须大于 0。 |
| `retries` | integer | 3 | 最大尝试次数，至少 1；408/429/5xx 和网络异常有限重试。 |
| `cache_ttl_seconds` | number | 21600 | 缓存有效秒数；0 每次联网检查，offline 可用过期缓存。 |
| `max_bytes` | integer | 134217728 | 单源响应最大字节数，至少 1。 |
| `conditional_requests` | boolean | true | 过期缓存请求带 ETag/Last-Modified；304 复用已校验缓存。 |

## pipeline.incremental

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `enabled` | boolean | true | 启用过滤、转换和二进制缓存；--rebuild 可对单轮关闭。 |
| `cache_dir` | string | cache_dir 同级 artifacts | 计算缓存目录，相对仓库根目录；可删除后重建。 |

## pipeline.manual

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `glob` | string | 必填 | 仓库内 glob，匹配原生 JSON/YAML；仅未指定 --jobs 时处理。 |
| `app` | string | 必填 | mihomo 或 sing-box。 |
| `behavior` | string | 无 | mihomo 的 domain/ipcidr/classical；仅前两种编译 MRS。 |

## pipeline.upstream

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `directory` | string | 必填 | 相对 --sukka-dir 的目录。 |
| `pattern` | string | 必填 | 目录内 glob，必须匹配到文件。 |
| `filter` | object | {} | mihomo 导入转换前公共过滤，使用内联字段。 |
| `copy_original` | boolean | false | mihomo 是否保存原始 TXT 快照。 |
| `remove_markers` | array | [] | sing-box 原生 JSON 标记清理；保留逻辑规则语义。 |

## pipeline.snapshots

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `source` | string | 必填 | URL 或仓库内文本路径；共享来源缓存。 |
| `output` | string | 必填 | 相对隔离目录的快照路径；正式发布须位于 rules/。 |

## compatibility.yaml

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `mihomo` | object | {} | 输出基础路径到旧 provider behavior 的映射；额外规则保存在 .full.yaml。 |
| `aliases` | object | {} | 兼容目标文件到当前产物文件的映射；复制完整字节，不引用历史脚本。 |
| `retired` | object | {} | 待退役路径到 retired 对象的映射；文件摘要不符拒绝删除。 |

## compatibility.retired

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `sha256` | string | 必填 | 允许退役旧文件的 64 位十六进制 SHA-256。 |
| `reason` | string | 必填 | 退役原因，供审核。 |

## unsupported.yaml 的每项

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `rules` | array | 必填 | 允许无法等价转换的完整规则字符串，仅逐条允许。 |
| `reason` | string | 必填 | 说明无法等价转换的原因。 |

## compilers.yaml 的每个客户端

| 字段 | 类型 | 省略时的默认值 | 含义与约束 |
| --- | --- | --- | --- |
| `repository` | string | 必填 | 官方 GitHub owner/repo；当前配置为 MetaCubeX/mihomo 和 SagerNet/sing-box。 |
| `channel` | string | 必填：latest-stable | 每轮解析最新正式版，不接受固定 version 或预发布版本。 |

## 完整执行顺序

1. 合并 sources，按 exact_match 选择去重方式；按 remove.types 剔除整类规则。
2. 应用 references、filter.coverage 与 remove 的精确/覆盖/文本排除。
3. 如启用 regional，执行地区变体统计；再执行 suffix_to_domain 改写。
4. 追加 add.rules，类型禁令仍有效；overrides_exclude 默认 true，可恢复普通排除。
5. 最终去重；merge_covered 默认 false；sort 默认 false。
6. 有 output 则写文本；有 convert.outputs 则转换/按 CLI 参数编译。

CIDR 是例外处理阶段：先对 sources/references 做 difference 或 intersection，再执行相同公共过滤、追加及转换；references 不重复作为普通文本删除名单。

## 覆盖和严格删除的边界

- exact_match=line 按完整有效行删除，区分大小写、逗号空格和尾字段，仍忽略 BOM、首尾空白及注释。迁移的旧任务默认 value，保持旧产物；新增模板显式使用 line。
- DOMAIN-SUFFIX 按标签边界覆盖 DOMAIN / DOMAIN-SUFFIX；example.com 不覆盖 badexample.com。
- DOMAIN-KEYWORD 可覆盖值包含关键词的 DOMAIN / DOMAIN-SUFFIX；关键词之间目前只判断相等。
- coverage_scope=all 增加单个 CIDR 完整覆盖与其他类型等值匹配，不推断通配符、正则、GEOIP/ASN 的跨类型包含关系。
- preserve_source 只控制 LIST 原行保留，客户端格式转换仍受目标支持范围限制。

## 高级接口与旧格式兼容

Python API 与 convert.filter、upstream.filter 使用下表内联字段。日常任务统一使用上面的 filter/remove/add，不需要第二套文件。历史 version=2 JSON 读取能力保留用于兼容回归；默认只发现当前 YAML 任务，旧配置需从 Git 历史查阅。

| 内联/API 字段 | 类型 | 默认 | 含义 |
| --- | --- | --- | --- |
| `preset` | string | 无 | 配置加载时引用 policies.yaml 策略，同名字段覆盖预设；预设不得递归引用。直接 Python API 须传展开后的策略。 |
| `mode` | string | exact | exact 精确剔除参照；covered 只留覆盖项；uncovered 剔除覆盖项；suffix_allow/suffix_deny 按后缀；regional 区域策略。 |
| `sort` | boolean | false | 最终按 render 文本排序；否则保留先出现的顺序。 |
| `merge_covered` | boolean | false | 可选覆盖合并：在最终去重后删除被现有 DOMAIN-SUFFIX 或更大 CIDR 完整覆盖的项。默认不合并；不创建更宽后缀、不合并关键词/正则、不跨选项或策略尾字段合并。 |
| `exact_match` | string | value | value 按规范化后的类型和值；line 按完整有效源行匹配，保留大小写、逗号空格、全部选项/策略字段差异。忽略首尾空白和注释。用于 references 的 exact 及 remove.rules。 |
| `preserve_source` | boolean | false | 任务 LIST 输出保留选中源行文本；不复制参照行。通常与 exact_match=line 同用。客户端转换仍用规范化规则；手动改写项使用新规则文本。 |
| `coverage` | array | [] | 额外覆盖参照规则字符串，与 references 合并。 |
| `coverage_scope` | string | domains | domains 保持旧域名覆盖语义；all 增加 IP 子网完整覆盖与其他类型精确规则匹配。IP 仅部分交叠不算完整覆盖；不推断两个正则/通配符表达式间的包含关系。 |
| `suffixes` | array | [] | suffix_allow/suffix_deny 的后缀列表，按域名标签边界匹配。 |
| `suffix_to_domain` | array | [] | 将列表中值完全相等的 DOMAIN-SUFFIX 改为 DOMAIN。 |
| `threshold` | integer | 5 | regional 的不同区域域名数量阈值，至少 1；重复行不增加计数。 |
| `regional_tlds` | array | regional 必填 | 区域顶级域名列表。 |
| `second_level_indicators` | array | regional 必填 | co、com 等二级域名标识。 |
| `special_purpose_cctlds` | array | regional 必填 | io 等不按普通区域变体剔除的后缀。 |
| `generic_tlds` | array | regional 必填 | com 等通用后缀。 |
| `drop_types` | array | [] | 内联/API 过滤的类型删除；YAML 任务使用 remove.types。支持 *。 |
| `remove` | array | [] | 内联完整规则删除；YAML 任务使用 remove.rules。默认按类型和值；exact_match=line 按完整有效行。 |
| `remove_coverage` | array | [] | 内联覆盖删除，独立于 mode；YAML 任务使用 remove.coverage。例如 DOMAIN-SUFFIX,cn 仅删除真实 cn 后缀域名规则。 |
| `remove_contains` | array | [] | 内联不区分大小写的包含删除；YAML 任务使用 remove.contains。 |
| `remove_markers` | array | [] | 内联标记删除；匹配前小写并去 -_.，YAML 任务使用 remove.markers。 |
| `remove_keys` | array | [] | 兼容 [类型, 值] 二元数组的删除键；建议使用 remove。 |
| `add` | array | [] | 内联追加规则；YAML 任务使用 add.rules。 |
| `add_overrides_exclude` | boolean | true | 内联追加可覆盖普通排除；永远不能覆盖类型删除。YAML 任务使用 add.overrides_exclude。 |

未知字段、错误类型、缺少必填项、输出冲突和依赖循环在构建前报错。空配置只放宽可选字段；不把错误吞掉。

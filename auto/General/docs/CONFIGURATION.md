# 配置参数完整参考

> 此文件由 `python auto/General/tools/config_reference.py` 生成。修改字段请同步 schema.py；CI 使用 --check 核对。

所有 JSON 对象可写 `description`（字符串，默认省略），仅作说明。未知字段会报错，不会静默忽略。

路径规则：recipe_dirs、conversion_dirs、policy_file、job_files、compatibility_file、unsupported_file 相对主配置文件；输入 path、下载/计算缓存相对仓库根；产物 output 相对隔离输出目录。路径不能越界。

配方只要求 job.json，其余四个文件按需创建。source 的 url/path/job 必须三选一；JSON 字符串里的反斜杠写作 `\\`。

数组中规则、后缀、类型与路径元素均使用字符串；sources/references、jobs、manual、snapshots 等数组使用对应表的对象。

过滤顺序与增删优先级见 [公共接口](API.md)；每种用法的完整可运行输入、配置、命令、预期结果见 [examples](../examples/README.md)。

配方 filter.json 不允许增删字段：drop_types/remove/remove_coverage/remove_contains/remove_markers/add 请分别写 remove.json 或 add.json。独立转换的 filter 使用内联字段。

## pipeline

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `version` | integer | 必填：2 | 配置格式版本。 |
| `output_root` | string | 必填 | 隔离输出目录，相对仓库根目录；不能覆盖 rules 或源代码。 |
| `cache_dir` | string | 必填 | 下载缓存目录，相对仓库根目录。 |
| `workers` | integer | 6 | 下载线程数 1..32；编译线程数最多 4。 |
| `targets` | array | [] | 目标客户端：mihomo、sing-box；命令行 --target 可覆盖。 |
| `unsupported` | string | report | report 记录转换遗漏；error 拒绝未在 unsupported_file 允许的遗漏。发布始终拒绝未审核遗漏。 |
| `network` | object | {} | 网络策略，见 network 表。 |
| `incremental` | object | {} | 计算/编译缓存，见 incremental 表。 |
| `recipe_dirs` | array | [] | 相对本配置文件的目录列表，递归发现 job.json。 |
| `conversion_dirs` | array | [] | 相对本配置文件的目录列表，递归发现独立转换 *.json。 |
| `policy_file` | string | 不加载 | 相对本配置的策略预设 JSON；对象键为 preset 名称。 |
| `compatibility_file` | string | 不加载 | 相对本配置的兼容映射文件。 |
| `unsupported_file` | string | 不加载 | 相对本配置的逐条转换例外文件。 |
| `jobs` | array | [] | 兼容内联 job 数组；新规则建议使用独立配方。 |
| `job_files` | array | [] | 兼容旧 job 数组文件列表，相对本配置。 |
| `conversions` | array | [] | 内联独立转换数组。 |
| `manual` | array | [] | 手写原生客户端文件入口，见 manual 表。 |
| `upstream` | object | {} | 键为 mihomo/sing-box，仅 --sukka-dir 指定时导入，见 upstream 表。 |
| `snapshots` | array | [] | 完整 full 构建的原始文本快照，见 snapshot 表。 |

## source

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `url` | string | 三选一 | HTTP(S) 输入 URL；与 path、job 互斥。 |
| `path` | string | 三选一 | 仓库内路径；full 中若有任务生成该路径，自动引用本轮结果。 |
| `job` | string | 三选一 | 引用任务 ID，自动先执行依赖；不能构成环。 |
| `format` | string | rules | rules / domainset / cidr / auto；job 结果已解析，不再次解析。 |
| `allow_empty` | boolean | false | 允许文本解析后没有规则；不允许 HTTP 空响应或 HTML，也不绕过 CIDR 任务空集检查。 |

## job

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `id` | string | 必填 | 全局唯一任务 ID；供 --jobs 和 source.job 引用。 |
| `sources` | array | 必填且非空 | 按顺序合并的 source 对象数组。 |
| `references` | array | [] | 参照 source 数组；含义由 mode 或 CIDR operation 决定。 |
| `output` | string | 必填 | 含扩展名的规则输出，相对隔离输出根；通常以 rules/ 开头。 |
| `enabled` | boolean | true | false 不参与默认选择；显式 --jobs 或被其他任务依赖时仍执行。 |
| `kind` | string | rules | rules 普通过滤；cidr 使用 Node.js 集合运算再进行公共后过滤。 |
| `operation` | string | cidr 时必填 | difference：源减参照；intersection：源与参照交集。 |
| `split_ipv6` | boolean | true | CIDR 分成基础名.txt 和基础名_ipv6.txt；false 输出到 output。 |
| `targets` | array | 继承 pipeline.targets | 自动转换的客户端；显式 convert.outputs 优先控制映射，仍受全局目标限制。 |
| `filter` | object | {} | 兼容内联过滤；不能与同目录配置重复定义同一字段。 |
| `legacy` | string | 无 | 兼容历史来源标签，仅元数据，不执行；正式配方已迁至 docs/legacy-map.json。 |

## filter

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `preset` | string | 无 | 配置加载时引用 policies.json 策略，同名字段覆盖预设；预设不得递归引用。直接 Python API 须传展开后的策略。 |
| `mode` | string | exact | exact 精确剔除参照；covered 只留覆盖项；uncovered 剔除覆盖项；suffix_allow/suffix_deny 按后缀；regional 区域策略。 |
| `sort` | boolean | false | 最终按 render 文本排序；否则保留先出现的顺序。 |
| `merge_covered` | boolean | false | 可选覆盖合并：在最终去重后删除被现有 DOMAIN-SUFFIX 或更大 CIDR 完整覆盖的项。默认不合并；不创建更宽后缀、不合并关键词/正则、不跨选项或策略尾字段合并。 |
| `exact_match` | string | value | value 按规范化后的类型和值；line 按完整有效源行匹配，保留大小写、逗号空格、全部选项/策略字段差异。忽略首尾空白和注释。用于 references 的 exact 及 remove.rules。 |
| `preserve_source` | boolean | false | 配方 LIST 输出保留选中源行文本；不复制参照行。通常与 exact_match=line 同用。客户端转换仍用规范化规则；手动改写项使用新规则文本。 |
| `coverage` | array | [] | 额外覆盖参照规则字符串，与 references 合并。 |
| `coverage_scope` | string | domains | domains 保持旧域名覆盖语义；all 增加 IP 子网完整覆盖与其他类型精确规则匹配。IP 仅部分交叠不算完整覆盖；不推断两个正则/通配符表达式间的包含关系。 |
| `suffixes` | array | [] | suffix_allow/suffix_deny 的后缀列表，按域名标签边界匹配。 |
| `suffix_to_domain` | array | [] | 将列表中值完全相等的 DOMAIN-SUFFIX 改为 DOMAIN。 |
| `threshold` | integer | 5 | regional 的不同区域域名数量阈值，至少 1；重复行不增加计数。 |
| `regional_tlds` | array | regional 必填 | 区域顶级域名列表。 |
| `second_level_indicators` | array | regional 必填 | co、com 等二级域名标识。 |
| `special_purpose_cctlds` | array | regional 必填 | io 等不按普通区域变体剔除的后缀。 |
| `generic_tlds` | array | regional 必填 | com 等通用后缀。 |
| `drop_types` | array | [] | 内联/API 过滤的类型删除；配方必须放 remove.json 的 types。支持 *。 |
| `remove` | array | [] | 内联完整规则删除；配方使用 remove.json.rules。默认按类型和值；exact_match=line 按完整有效行。 |
| `remove_coverage` | array | [] | 内联覆盖删除，独立于 mode；配方放 remove.json.coverage。例如 DOMAIN-SUFFIX,cn 仅删除真实 cn 后缀域名规则。 |
| `remove_contains` | array | [] | 内联不区分大小写的包含删除；配方使用 remove.json.contains。 |
| `remove_markers` | array | [] | 内联标记删除；匹配前小写并去 -_.，配方使用 remove.json.markers。 |
| `remove_keys` | array | [] | 兼容 [类型, 值] 二元数组的删除键；建议使用 remove。 |
| `add` | array | [] | 内联追加规则；配方使用 add.json.rules。 |
| `add_overrides_exclude` | boolean | true | 内联追加可覆盖普通排除；永远不能覆盖类型删除。配方使用 add.json.overrides_exclude。 |

## remove

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `coverage` | array | [] | 删除被这些完整规则覆盖的源项。可与 rules/types 并用，不改变 references 的 mode。覆盖类型范围由 filter.coverage_scope 控制。 |
| `types` | array | [] | 本配方整类删除，类型不区分大小写并识别别名；* 删除所有类型。 |
| `rules` | array | [] | 精确删除的规则字符串；默认按类型和值，filter.exact_match=line 则区分全部字段与大小写。 |
| `contains` | array | [] | 渲染后的规则文本包含任意项则删除，不区分大小写；空白项忽略。 |
| `markers` | array | [] | 规则值的标记删除，匹配前小写并去 -_.；空白项忽略。 |

## add

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `rules` | array | [] | 过滤和改写后追加，最终去重；类型删除对追加同样生效。 |
| `overrides_exclude` | boolean | true | false 使追加项接受普通排除判断；regional 和 suffix_to_domain 不对追加重新运行。 |

## conversion

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `source` | object | 独立转换必填 | source 对象；配方 convert.json 自动取 job.output，不填写此字段。 |
| `outputs` | object | 必填且非空 | mihomo/sing-box 到无扩展名输出路径的映射。 |
| `filter` | object | {} | 可选转换前过滤；使用 filter 表的内联字段，包括 drop_types。 |
| `local` | boolean | 独立 true / 配方 false | 是否参与 local；配方默认 false，避免读取尚未生成的源文件。 |

## network

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `timeout` | number | 30 | 单次请求超时秒数，必须大于 0。 |
| `retries` | integer | 3 | 最大尝试次数，至少 1；408/429/5xx 和网络异常有限重试。 |
| `cache_ttl_seconds` | number | 21600 | 缓存有效秒数；0 每次联网检查，offline 可用过期缓存。 |
| `max_bytes` | integer | 134217728 | 单源响应最大字节数，至少 1。 |
| `conditional_requests` | boolean | true | 过期缓存请求带 ETag/Last-Modified；304 复用已校验缓存。 |

## incremental

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `enabled` | boolean | true | 启用过滤、转换和二进制缓存；--rebuild 可对单轮关闭。 |
| `cache_dir` | string | cache_dir 同级 artifacts | 计算缓存目录，相对仓库根目录；可删除后重建。 |

## manual

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `glob` | string | 必填 | 仓库内 glob，匹配原生 JSON/YAML；仅未指定 --jobs 时处理。 |
| `app` | string | 必填 | mihomo 或 sing-box。 |
| `behavior` | string | 无 | mihomo 的 domain/ipcidr/classical；仅前两种编译 MRS。 |

## upstream

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `directory` | string | 必填 | 相对 --sukka-dir 的目录。 |
| `pattern` | string | 必填 | 目录内 glob，必须匹配到文件。 |
| `filter` | object | {} | mihomo 导入转换前公共过滤，使用内联字段。 |
| `copy_original` | boolean | false | mihomo 是否保存原始 TXT 快照。 |
| `remove_markers` | array | [] | sing-box 原生 JSON 标记清理；保留逻辑规则语义。 |

## snapshot

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `source` | string | 必填 | URL 或仓库内文本路径；共享来源缓存。 |
| `output` | string | 必填 | 相对隔离目录的快照路径；正式发布须位于 rules/。 |

## compatibility

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `mihomo` | object | {} | 输出基础路径到旧 provider behavior 的映射；额外规则保存在 .full.yaml。 |
| `aliases` | object | {} | 兼容目标文件到当前产物文件的映射；复制完整字节，不引用历史脚本。 |
| `retired` | object | {} | 待退役路径到 retired 对象的映射；文件摘要不符拒绝删除。 |

## retired

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `sha256` | string | 必填 | 允许退役旧文件的 64 位十六进制 SHA-256。 |
| `reason` | string | 必填 | 退役原因，供审核。 |

## unsupported_entry

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `rules` | array | 必填 | 允许无法等价转换的完整规则字符串，仅逐条允许。 |
| `reason` | string | 必填 | 说明无法等价转换的原因。 |

## compiler

| 参数 | 类型 | 默认值 / 必填 | 含义、作用范围与约束 |
| --- | --- | --- | --- |
| `repository` | string | 必填 | 官方 GitHub owner/repo；当前配置为 MetaCubeX/mihomo 和 SagerNet/sing-box。 |
| `channel` | string | 必填：latest-stable | 每轮解析最新正式版，不接受固定 version 或预发布版本。 |

## 模式细节与优先级

- `exact`：默认 exact_match=value，references 中类型和值相同的规则被排除；line 则匹配完整有效源行，区分全部选项、大小写和策略字段。普通去重包含有效选项，line 模式按原行去重。
- `covered/uncovered`：默认 coverage_scope=domains 支持 DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD；all 增加 IP 子网完整覆盖与其他类型精确匹配，不推断任意正则间的包含关系。DOMAIN 不覆盖 DOMAIN-SUFFIX。
- `suffix_allow/suffix_deny`：对规则 value 作后缀匹配；建议用于域名输入。后缀有标签边界，example.com 不匹配 badexample.com。
- `regional`：统计同名主域的不同区域变体，达到 threshold 时剔除区域变体；通用与特殊用途后缀按配置保留。
- `add.overrides_exclude=true` 可恢复普通排除的项，但不能恢复 remove.types 禁止的类型；追加项不会再次进入区域统计和类型改写。
- 默认只精确去重，merge_covered=false；显式启用后才移除已有后缀或网段完整覆盖的规则，不创建更宽规则。
- 配方 filter 的 preset 先展开，再由该配方字段覆盖；job.filter 与同目录文件重复定义字段会报错。
- 全局 targets/--target 限制启用的适配器。convert.outputs 覆盖该源的默认输出映射；没有显式映射时按 job.output 自动推导客户端路径。
- 各路径文件名区分大小写；输出基础路径不含 .yaml/.json/.mrs/.srs，适配器自动生成扩展名。

## 错误处理

配置错误在下载前失败；必要来源失败不使用过期缓存冒充成功；无有效规则须显式 allow_empty。缓存缺失或损坏只影响速度，会重新计算。编译失败保留上一轮完整隔离产物。

当前配置不提供全局类型删除，也不支持任意脚本路径、eval 或自定义 shell 命令。新增应用使用现有公共能力时只需 JSON；新增算法才需要实现公共方法和相应回归样例。

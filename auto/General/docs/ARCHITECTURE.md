# 目录职责与处理流程

入口是 `python auto/build.py`。业务名单、来源 URL 和输出位置放在单任务 YAML；Python 方法处理通用规则语义；客户端差异放在各自适配器中。

## 活动目录

| 路径 | 职责 | 日常是否修改 |
| --- | --- | --- |
| `auto/build.py` | 命令行入口 | 通常不改 |
| `auto/General/config/pipeline.yaml` | 任务发现、下载、缓存、并发、原生导入入口 | 修改全局构建行为时 |
| `config/tasks/<名称>.yaml` | 一项业务的来源、参照、筛选、增删及输出；纯转换也在这里 | 新增或修改任务时 |
| `config/regional/<名称>.yaml` | 国家变体任务，使用相同结构和专用 regional 段 | 调整地区任务时 |
| `config/policies.yaml` | 可复用过滤预设 | 调整通用区域策略时 |
| `config/compilers.yaml` | 编译器官方仓库与 latest-stable 通道 | 通常不改，不填固定版本 |
| `config/compatibility.yaml` | 既有订阅输出行为、别名、已审核退役文件 | 修改兼容行为时 |
| `config/unsupported.yaml` | 无法等价转换的逐条例外及原因 | 审核后修改 |
| `rulekit/api.py` | 稳定的 Python 公共接口 | 新增通用能力时 |
| `rulekit/model.py` | Rule、文本解析、保持顺序的去重 | 改解析语义时 |
| `rulekit/filter/engine.py` | 固定顺序组合过滤步骤 | 改处理顺序时 |
| `rulekit/filter/matching.py` | 后缀树、覆盖索引 | 改匹配算法时 |
| `rulekit/filter/selection.py` | 精确、包含、标记、后缀、覆盖选择 | 改通用选择条件时 |
| `rulekit/filter/regional.py` | 区域域名变体过滤 | 改区域算法时 |
| `rulekit/filter/types.py` | 按类型批量删除 | 改类型语义时 |
| `rulekit/filter/merge.py` | 可选覆盖合并，默认关闭 | 改合并语义时 |
| `rulekit/filter/native.py` | 原生 JSON 标记清理，保留逻辑条件 | 改原生输入处理时 |
| `rulekit/filter/cidr/` | Python 包装与 Node.js CIDR 集合运算、独立 npm 依赖 | 改 IP 集合算法时 |
| `rulekit/convert/` | LIST 序列化、适配器加载、兼容行为 | 通常不改 |
| `auto/mihomo/convert.py` | YAML、provider behavior 和 MRS 编译参数 | 改 mihomo 支持时 |
| `auto/sing-box/convert.py` | JSON 字段映射和 SRS 编译参数 | 改 sing-box 支持时 |
| `rulekit/config_io.py` | YAML/历史 JSON 读取，重复键及数据类型检查 | 改读取语义时 |
| `rulekit/tasks.py` | 统一任务空值归一化，编译为内部过滤/转换配置 | 新增任务能力时 |
| `rulekit/task_template.py` | 按字段定义生成中文注释模板 | 参数变化时 |
| `rulekit/config.py` / `schema.py` | 任务发现、预设展开、校验、依赖排序 / 参数定义 | 增加参数时 |
| `rulekit/editor_schema.py` / `schemas/task.schema.json` | 从同一字段定义生成编辑器 schema；允许合法空字段 | 参数变化后由工具重新生成 |
| `rulekit/sources.py` | 下载、条件请求、共享缓存、原子写入 | 通常不改 |
| `rulekit/fingerprints.py` / `cache.py` | 内容及代码指纹 / 校验缓存 | 改增量行为时 |
| `rulekit/compiler.py` | 编译器身份、编译、二进制缓存 | 改编译行为时 |
| `rulekit/pipeline.py` | 编排以上方法，生成完整隔离产物 | 通常不改 |
| `rulekit/catalog.py` | 生成总目录与客户端 catalog，区分完整规则、子集与别名 | 改统计展示时 |
| `tools/install_compilers.py` | 解析正式版本并下载/校验 | 上游附件布局变化时 |
| `tools/publish_rules.py` | 校验完整发布包、所有权、无变化判断、提交推送 | 改发布流程时 |
| `tools/compare_outputs.py` | 对比两套产物 | 按需运行 |
| `tools/config_reference.py` | 生成参数表和编辑器 schema / 检查是否同步 | 参数变化后运行 |
| `tools/check_independence.py` | 仅用活动实现、配置及必要输入在临时副本中构建 | 调整依赖或清理目录后运行 |
| `tools/build_summary.py` | Actions 缓存统计摘要 | 工作流调用 |
| `examples/` / `tests/` | 可运行场景 / 语义与发布回归 | 新能力应同步补充 |
| `.cache/sources/` | 下载内容、ETag、Last-Modified、摘要、检查时间 | 可删除，离线运行需要保留 |
| `.cache/artifacts/` | 按内容寻址的过滤、转换、编译结果 | 可删除，自动重新计算 |
| `.build/` | 完整隔离产物、编译器、上游检出 | 可按需清理，不属于源码 |

表中省略前缀的路径均相对 `auto/General/`。`auto/Anywhere/` 与 GeoIP 有自己的构建流程。

仓库根 `.zed/settings.json` 只指定 Rulekit 任务的编辑器 schema 关联，不修改运行配置或关闭其他 YAML 的校验。业务配置仍是一任务一份 YAML。

## 从配置到发布

1. 读取 pipeline.yaml，扫描 tasks 和 regional 下的单文件任务；归一化可选空字段，展开预设，将同一任务的 filter/remove/add/convert 编成内存策略。纯转换共享入口，不依赖中间文件。
2. 校验字段、来源、路径和输出冲突；按来源和参照关系排列依赖，遇到循环立即失败。
3. 按 URL 去重并共享下载。有效缓存直接读取；过期时按 HTTP 条件请求检查；下载失败不能当成空输入。
4. 解析为 Rule。计算任务指纹：输入及参照规则的有序内容、策略、算法实现。命中且摘要有效则恢复规则和统计，否则执行公共过滤或 CIDR 运算。
5. 将过滤结果交给目标适配器。转换缓存只缓存转换结果，当前转换例外和兼容配置仍会重新检查。
6. 导入手写原生文件和可选上游，保留快照。原生 JSON 不经过扁平化，防止改变 AND/OR 逻辑。
7. 对需要二进制的输出，验证编译器版本和实际文件摘要；用输入、编译参数和编译器身份匹配缓存，仅执行未命中的编译任务。
8. 生成兼容别名、统计目录 catalog、完整文件摘要、provider 信息和本轮审计报告。目录复用转换计数，与规则一同校验发布。所有阶段成功后才替换隔离输出目录；失败保留上一轮完整目录。
9. 发布器核验源提交、当前配置、完整任务、完整文件、二进制和允许的转换例外。
10. 对比待发布内容；无实质变化则结束。需要发布时只更新受本流水线管理的文件，校验后清理已退役产物，通过正常 Git push 防止覆盖并发更新。

计算缓存始终补齐完整输出包，不提交只有变化文件的残缺包。下载、过滤、转换、编译、发布均可独立失败并给出错误位置。

## 增量构建与无变化发布

### 两类指纹

本轮报告的 `inputs` 保存实际读取文本的 SHA-256，供审计追溯。计算缓存使用解析后的有序规则（类型、值、选项）和有效策略，不把运行时间、GitHub run ID 或说明文字当作规则变化。

过滤和转换的指纹包含相关实现文件内容。修改实现会失效缓存；只修改说明文档或任务描述不会触发无关重算。依赖任务以输出规则参与下游指纹：上游配置改变但结果相同，下游可继续复用。

编译缓存还包含目标客户端、实际编译器文件 SHA-256、版本输出、平台、所有有效命令参数和转换输入。每轮仍检查 latest-stable，版本更新后重新编译对应产物。安装器缓存和产物缓存是不同层次。

缓存缺失、版本不符、JSON 损坏、条目摘要不符或二进制摘要不符时重新生成；不会为了命中率绕过校验。缓存可随时删除，不能把缓存视为备份。

### 日期变化的边界

计算阶段使用已解析规则，所以普通来源注释不影响过滤结果。发布快照和原生规则时，仅忽略整行已知日期注释字段：`Last Updated`、`Updated`、`Generated at`、`Generated on`、`更新时间`、`更新日期`、`生成时间`，值须是受支持的 ISO 日期/时间。

不会忽略许可证、来源 URL、未知注释字段、规则中的日期、正则、选项、大小写敏感值或有意义的顺序。没有通过精确格式识别的变化仍按真实变化处理。

原始快照仅改变以上日期时，仓库保留最近一次有意义发布的原文；Actions 本轮产物保留实际抓取版本。若同一轮其他文件需要发布，发布报告会记录 `publication.retained_date_only`，并将发布文件摘要调整为仓库实际保留的字节。

因此仓库 original 快照代表“最近一次有实质变化的发布版本”，不承诺每次抓取都与上游逐字节相同。需要本次精确原文时使用本轮 Actions artifact。

### 两类报告

| 位置 | 含义 | 无变化时是否更新 |
| --- | --- | --- |
| Actions artifact / `.build/current/build-report.json` | 本轮运行的输入、源提交、编译器、完整文件、缓存统计和耗时 | 每轮生成 |
| `rules/_meta/build-report.json` | 最近一次正式发布记录 | 否 |
| `rules/_meta/compiler-lock.json` | 最近一次发布所用编译器 | 版本/附件等发布属性变化时更新 |
| `rules/_meta/rulekit-manifest.json` | 最近发布的文件所有权与实际摘要 | 实质发布时更新 |

只改变运行编号、检查时间或上游提交号，不能单独触发提交。编译器变化、产物内容/路径变化、provider 行为变化、转换例外变化和受管理文件退役仍会触发发布。无变化判断在完整包校验之后，缺文件或坏摘要不会被跳过。

### 缓存操作与清理

```sh
# 第二次运行应出现大量 reused，规则文件摘要相同
python auto/build.py --config auto/General/examples/pipeline.yaml --offline
python auto/build.py --config auto/General/examples/pipeline.yaml --offline

# 忽略计算和编译缓存，便于比较；下载策略保持配置中的设置
python auto/build.py --config auto/General/examples/pipeline.yaml --offline --rebuild
```

`incremental.enabled=false` 为配置层关闭计算缓存；`--rebuild` 是单轮覆盖。两者均不读写计算缓存。需要联网重新检查来源时设置 `network.cache_ttl_seconds=0`，不要同时使用 `--offline`。

`network.conditional_requests=true` 在缓存过期后发送 ETag/Last-Modified。304 复用经过摘要校验的原文；即使上游 200 返回相同内容，也更新检查时间，避免每次都重新下载。必要下载失败仍终止，不静默使用过期内容。

缓存目录占用随不同历史内容增加，可在确认无构建运行时删除 `.cache/artifacts/`，下一轮会重建；删除 `.cache/sources/` 后离线构建将缺少远程来源。不要删除 `.build` 中仍需审核的产物。

### 工作流开销

规则运行恢复来源及计算缓存，保留完整产物上传和受限发布。local 模式不安装 Node.js；full 的 CIDR 组件仍使用独立锁定的 npm 依赖。编译器已缓存时验证现有文件，不重复下载。

纯 Markdown / docs 变更由 `Rules documentation` 检查参数表和纯 Python 示例，不触发正式规则构建。代码、配置、运行示例和规则源变化仍走 `Rules v2`。混合提交会按匹配路径执行各自检查。

当前并未跳过整台 runner 或所有依赖安装；节约主要来自重复过滤、转换、MRS/SRS 编译和无效 Git 提交。真实统计见每轮 `incremental`（built/reused）和 `elapsed_seconds`，不使用固定提速承诺。

## 历史实现

旧 Python、Node.js、JSON 配置、工作流归档及其映射已从当前目录移除。当前构建只使用上表中的活动实现与配置。历史文件仍可通过 Git 查阅和恢复，具体提交与命令见 [运行维护](OPERATIONS.md#历史文件清理与恢复)。

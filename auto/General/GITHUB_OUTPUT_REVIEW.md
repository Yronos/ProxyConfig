# GitHub 预览产物分析

本文是早期预览产物的历史审计；所列上线阻碍已在正式版处理中修复或给出明确迁移方式，实际发布结果见 [DEPLOYMENT.md](DEPLOYMENT.md)。

分析日期：2026-12-03（Asia/Shanghai）。用户提供的 artifact 名称：`rules-v2-47118578796-1`。
分析目录：`auto/General/.build/github-output/`。

**结论：本次 full 构建的产物完整性验收通过，已经验证到过滤、转换、上游导入和二进制编译阶段；尚不能直接覆盖生产目录并删除旧流程。**

本次只读取产物和现有源码，生成审计记录，没有改写规则、业务配置、工作流或下载产物，没有提交、推送或启用发布。

## 1. 已核验的结果

| 检查 | 结果 |
| --- | --- |
| 构建模式 | `full` |
| 过滤任务 | 48 个，与当前配置的完整执行顺序一致，无输出为 0 的任务 |
| 记录的输入 | 200 项 |
| 规则文件 | 555 个，逐文件 SHA-256 全部与 build-report 一致，无缺失或额外规则文件 |
| 文本与规则集 | 10 TXT、40 LIST、3 CONF、160 YAML、111 JSON |
| 编译产物 | 120 MRS、111 SRS；报告均记录 compiled=true，引用路径完整 |
| 二进制检查 | 120 个 MRS 的 Zstandard 数据、111 个 SRS 的 zlib 数据均成功解压，文件标识符合本次产物格式 |
| 结构检查 | 160 个 YAML 的 payload 标量列表、111 个 JSON 的规则集外层结构均可读取 |
| Sukka 导入 | 71 个 mihomo 源输入、68 个 sing-box 原生输入 |
| 原生 JSON | 产物内容哈希与报告记录的原生输入哈希一致 |
| 编译器 | 本轮报告记录 mihomo v1.19.34、sing-box v1.14.7，Linux amd64 |
| Amazon 按类型删除 | remove.json.types 实际删除 2 条 USER-AGENT，业务输出 119 条 |
| 与前次本地 full 文本构建比较 | 61 个共同输入哈希一致，144 个共同输出哈希全部一致 |

编译器锁文件的解析时间为 `2026-12-03T13:43:09.823335+00:00`，即北京时间 21:43:09。版本号描述本次构建，不表示今后固定版本或当前重新查询的最新版。

配置哈希为 `1f1f6ab1df029d45ac89b5ab925bc4c04f88ee7ff3549ce0f5ae694f249c8161`。Windows 的目录排序与 Linux 不同；按 Linux 大小写敏感排序重新发现配置后，与产物中的哈希完全一致。这不是配置丢失或使用了不同业务设置。

检查边界：本次没有重新运行客户端，也没有用实际代理配置加载并验证分流。二进制解压不等于客户端行为验收，40 个 classical 主 YAML 本来就不参加 MRS 编译。只有解压目录，没有原始 artifact ZIP，因此未验证 GitHub 页面上压缩包的 digest。

## 2. 与当前仓库 rules 的差异

使用已有 compare_outputs.py 比较：

| 分类 | 文件数 |
| --- | ---: |
| 相同 | 220 |
| 变化 | 188 |
| 新增 | 147 |

这里“相同”的标准按格式不同：LIST/TXT/CONF 忽略注释、空白行和顺序；JSON 比较解析内容；YAML 和二进制比较字节。它不是语义等价率。

97 个已有 YAML 的字节发生变化，其中 45 个的 payload 字符串集合相同，只是引号、注释、排版或顺序变化；其余需结合实际规则和 behavior 看待。JSON 拆分为多个规则对象等结构变化也不能简单按文件字节认定为丢规则。

共有 8 份既有文本列表的规则集合变化：

| 文件 | 旧条数 | 新条数 | 新增 | 删除 |
| --- | ---: | ---: | ---: | ---: |
| rules/lite/AI.list | 59 | 60 | 1 | 0 |
| rules/lite/Domestic.list | 865 | 869 | 4 | 0 |
| rules/lite/Global.list | 1145 | 1148 | 3 | 0 |
| rules/lite/Lan.list | 31 | 32 | 1 | 0 |
| rules/lite/Microsoft.list | 87 | 88 | 1 | 0 |
| rules/lite/reject.list | 80164 | 80104 | 179 | 239 |
| rules/RejectDesktop.list | 1953 | 1981 | 146 | 118 |
| rules/RejectSupplements.list | 689 | 762 | 93 | 20 |

AI、Lan、Microsoft 增加的那一条都是下一节列出的 Sukka 标记。Domestic 和 Global 除标记外还增加了业务域名。拒绝类列表包含实际域名增加、删除和部分 DOMAIN/DOMAIN-SUFFIX 类型变化，不能一律归为格式差异。

同输入的 144 个本地结果与 GitHub 完全一致，说明这部分没有观察到跨平台输出差异；当前仓库旧文件可能使用不同输入快照，不能把旧文件差异直接等同于新版算法错误，也不能仅凭数量合理就证明业务语义等价。

## 3. 切换前必须处理的兼容问题

### 3.1 旧 MRS 地址不能全部沿用

在 `rules/mihomo/` 中发现 **36 个已有 .mrs 路径本轮不再生成**：

- 35 个对应的主 YAML 已改为 `classical`，另生成 `.domain.mrs` 或 `.ipcidr.mrs` 子集。
- 1 个是旧根目录 `rules/mihomo/connectivity_check.mrs`；当前配置生成的是 `rules/mihomo/lite/connectivity_check.mrs`。现有旧转换脚本也已使用 lite 路径，应将根目录文件作为历史引用单独核实。

典型例子：

| 旧地址 | 当前完整主文件 | 子集文件 |
| --- | --- | --- |
| rules/mihomo/lite/Amazon.mrs | rules/mihomo/lite/Amazon.yaml，classical | Amazon.domain.mrs |
| rules/mihomo/lite/Global.mrs | rules/mihomo/lite/Global.yaml，classical | Global.domain.mrs |
| rules/mihomo/lite/Google.mrs | rules/mihomo/lite/Google.yaml，classical | Google.domain.mrs |
| rules/mihomo/lite/Streaming.mrs | rules/mihomo/lite/Streaming.yaml，classical | Streaming.domain.mrs |
| rules/mihomo/DirectSupplements.mrs | rules/mihomo/DirectSupplements.yaml，classical | DirectSupplements.domain.mrs |
| rules/mihomo/ProxyHK.mrs | rules/mihomo/ProxyHK.yaml，classical | ProxyHK.domain.mrs |

上表“完整”指该目标适配器支持的规则；下一节明确报告的不支持项仍然不包含在主 YAML 内。

共 40 个 classical 主文件、49 个标为 subset 的派生 YAML。`.domain.mrs` 不包含 DOMAIN-KEYWORD、PROCESS-NAME、IP-ASN 等其他类型；`.ipcidr.mrs` 也不能替代包含其他条件或选项的主文件。不能把这些子集直接改回原来的文件名并声称完整兼容。

正式发布前需按订阅引用逐个选择：改用主 YAML，并设置 `behavior: classical`、`format: yaml`；或明确只使用对应子集。保留旧地址但不再更新会留下过期内容，直接删除则可能破坏外部订阅。

完整 36 项对应关系见 `.build/github-audit/audit.json` 的 `missing_old_mrs`。GeoIP 由其他流程负责，未计入这 36 项。

### 3.2 本次有 5 处明确报告的转换遗漏

| 源列表 | 规则 | 受影响目标 |
| --- | --- | --- |
| lite/AI.list | Google 跳转 Gemini 的 URL-REGEX | mihomo、sing-box，各 1 处 |
| lite/Amazon.list | Amazon Video 的 URL-REGEX | mihomo、sing-box，各 1 处 |
| lite/Domestic.list | DOMAIN-WILDCARD,qhimgs?.com | sing-box，1 处 |

这是 **3 条不同源规则在目标中累计 5 处遗漏**。源 LIST 仍保留这些规则；目标转换没有保留，且 pipeline.json 的 `unsupported: report` 允许继续成功。

这不意味着目标客户端永远无法通过其他表达式实现同等行为；这里描述当前适配器的实际结果。正式接管前应明确接受哪些损失、哪些需要目标专用表达方式，不能把绿色构建当成完全无损转换。

USER-AGENT 被 Amazon 的 remove.json 主动删除属于用户配置效果，与这里的 unsupported 不同。

### 3.3 新的 Sukka 标记没有被既有清理配置覆盖

本轮存在如下域名：

```text
7h15.rul353t.1s.m4d3.by.sukk4w.skk.moe
```

它出现在 **185 个文本产物** 中，是相同标记跨多个输出重复出现，不是 185 条不同业务规则：

- 89 个 mihomo Sukka 文本产物。
- 64 个 sing-box Sukka 原生 JSON（当前设计原样保留原生 JSON）。
- 32 个其他文本产物，包含 AI、Domestic、Global、Lan、Microsoft、Streaming、RejectDesktop 和三个 domainset 转换及派生文件。

当前 AI/Global 等配方的 remove.json 和 mihomo upstream 的 remove_markers 包含旧拼写，却不匹配这个新拼写。旧仓库本身也有该标记残留，因此这不是全部由新版引入的回归，但不能视为清理已完成。

**有 11 组 mihomo Sukka 的 .domain.yaml/.domain.mrs 子集仅包含这个标记。** 例如 `rules/mihomo/sukka/ip/cdn.domain.yaml`，而其 classical 主文件实际上是“标记域名 + 三条 IP-CIDR”。这会增加无业务必要的产物，也可能令原本纯 IP 的列表变成混合列表。

建议按来源和配方范围补充标记清理：需要清理的业务配方放在对应 remove.json 的 markers；mihomo 上游导入使用其现有 filter 配置。sing-box 原生 JSON 是否清理需要明确策略，再实现结构化处理，不能对任意 JSON 做全文替换。原文中的版权注释和来源记录无需删除。

清理标记后也不应假设所有 classical 都能变回 ipcidr/domain；有些文件仍包含 no-resolve、IP-ASN、DOMAIN-KEYWORD 等真实条件。

### 3.4 旧原始副本及非本流水线文件不会全部重建

本轮不生成的旧文件还包括：

- 15 个 `rules/{surge,mihomo,loon}/original/` 原始下载副本。
- 71 个 `rules/mihomo/sukka/**/*.txt` 上游文本副本。
- GeoIP、Anywhere 的产物及其他必要手写源文件。

其中前两项若有外部订阅，需要迁移订阅或补充兼容输出。后面的独立产物与源文件必须按其所有权保留。

**不能使用产物目录对整个 rules 执行带删除的镜像同步。** `old_only_files` 是差异清单，绝不是可删除清单。

## 4. 其他观察

- 5 个 IPv6 TXT 只有换行：四个 CloudIP 输出和 RejectIP 输出。对应任务的结果只有 IPv4；拆分后 IPv6 为空与报告一致，不是下载损坏。也不能据此认为已经覆盖 IPv6 来源。
- 110 个 SRS 的格式版本为 2，`rules/sing-box/manual/test.srs` 为 4。其源文件本来声明 version 4，旧仓库同一路径也是版本 4；这不是新版偷偷升级全部 SRS。客户端加载仍需验收。
- 产物报告有输入与配置哈希，但缺少本仓库提交 ID 和 Sukka 检出提交 ID。正式发布时宜补充运行编号与这两个版本标识，便于回溯。
- 当前工作流没有生产发布步骤，也没有定时接管。本次产物不能证明发布权限、提交冲突处理、失败时不发布和定时更新已验证。
- 本次没有可用的完整运行计时日志，不能据此量化提速比例。

## 5. 建议的下一步

1. 先处理标记清理，并明确 5 处 unsupported 的目标策略。
2. 按 36 项旧 MRS 路径及原始副本清单确认订阅兼容方案。
3. 修改后再次运行 full + compile + upstream；审核剩余 unsupported 和 provider 清单。
4. 用实际 mihomo/sing-box 客户端配置加载验收，尤其验证 classical 主 YAML 和所选二进制子集。
5. 补齐统一定时发布、产物所有权清单及并发提交处理，再停用已覆盖的旧工作流。

本轮可以判定“真实 GitHub 全量预览构建已经产出完整结果”；不能判定“已经可以无条件删除旧实现”。

## 6. 本地证据和复查

以下文件均放在被 Git 忽略的 `.build` 目录，不需要上传大体积产物：

- `.build/github-output/build-report.json`：原构建报告。
- `.build/github-output/mihomo-providers.json`：原 provider 行为与二进制路径。
- `.build/github-comparison.json`：555 个生成文件与当前仓库的比较。
- `.build/github-audit/audit.json`：逐项完整性结果、36 个 MRS 路径映射、185 个标记文本路径，以及 8 份列表的具体增删项。
- `.build/github-audit/analyze.py`：本轮只读审计脚本，使用本机 Python 3.14 的 Zstandard 模块；不会改变输入文件。

审计脚本依赖本地保留的 `.build/revision3-verified/build-report.json` 和 `.build/github-comparison.json`，用于追溯此次分析，不是新增的生产构建入口。

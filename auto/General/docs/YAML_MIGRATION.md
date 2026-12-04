# 单任务 YAML 重构与验证

日期：2026-12-04。下文记录本轮重构及本地验证结果；GitHub 构建与正式发布状态以对应提交的 Rules v2 运行结果为准。此前已上线的公共引擎记录见 [VALIDATION](VALIDATION.md) 与 [DEPLOYMENT](../DEPLOYMENT.md)，不要将两轮状态混为一谈。

## 交付结构

| 位置 | 本轮结果 |
| --- | --- |
| config/tasks/ | 46 份普通任务 YAML，包含原来的 12 个纯转换任务 |
| config/regional/ | 15 份国家变体任务 YAML，保留专用算法和共享地区表 |
| config/pipeline.yaml | version=3，统一发现任务；缓存、上游、快照和全局目标保持原业务值 |
| config/{policies,compatibility,unsupported,compilers}.yaml | 共享设置迁移为有中文说明的 YAML，无需为每项任务复制 |
| examples/task-template.yaml | 完整字段模板；来源、过滤、删除、追加及输出均附中文说明 |
| auto/legacy-config/json-v2/ | 188 份旧 JSON 配置和示例原样归档，默认不读取 |

原活动 config/recipes、config/convert 已移至归档，空 config/jobs、config/filter 已删除。现有 61 项任务默认启用 60 项，reject-black 仍未默认启用。GeoIP 和 Anywhere 保持原来的独立流程，用户 README 需求原文保留。

## 配置行为

每个任务在同一份文件内完成读取 sources/references、filter/remove/add 处理、可选 LIST/TXT 输出及客户端转换。纯转换不再使用另一套字段。可选段或字段留空、null、空字符串、{}（对象段）或省略均按对应默认值处理；false、0、[] 按实际类型保留。

id 与至少一个有效来源必填。来源的 path/url/job 三选一。错误类型、未知字段、重复 YAML 键、重复 ID、输出冲突和依赖环仍报错。转换输出完全由 convert.outputs 显式控制，不因全局 targets 而在空段时隐式生成文件。

默认仍精确去重，覆盖合并仍需显式打开。既有任务保留原匹配语义；新模板明确使用 exact_match=line 与 preserve_source=true。规则覆盖能力沿用已验证的 DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD 及 IP 等边界，详见 [CONFIGURATION](CONFIGURATION.md)。

新依赖单列在 auto/General/requirements.txt；Rules v2 的 verify/build/publish 和 Rules documentation 都已增加依赖安装。发布器默认读取 YAML，并将展开后的完整任务配置纳入摘要核对。旧 JSON 加载能力仅保留用于兼容及历史回归。

## 实际验证结果

| 检查 | 结果 |
| --- | --- |
| Python 回归 | 75 项全部通过，包含新增 11 项 YAML 任务测试和 1 项 YAML 发布配置测试 |
| Node.js CIDR | 3 项全部通过 |
| 所有可运行示例 | 通过，包括 7 个文件筛选场景的精确输出 |
| 参数表同步检查 | 通过；文档由实际字段定义生成 |
| actionlint | Rules v2、Rules documentation、Sync workflows、Anywhere 通过 |
| 归档独立性 | 不复制任何 legacy 目录的临时环境中，plan/local 通过，生成 70 个文件 |
| 旧配置归档完整性 | 188 份 JSON 与 HEAD 原路径内容一致；规范化 CRLF/LF 后逐份核对，每个移走文件都有归档 |
| 完整离线构建 | 60 个启用任务、200 个来源、611 个规则文件、213 个标记已编译文件（含兼容别名） |
| 最终完整产物与迁移前比较 | same=611，changed=0，new=0，missing=0；逐字节比较 |
| local 产物迁移前后比较 | same=70，changed=0，new=0，missing=0；逐字节比较 |
| 未审核转换遗漏 | 0；原有 4 条按输出统计的明确例外保持原样 |

最终完整构建复用了 60 项过滤、153 项转换和 212 项二进制编译缓存，这三阶段本轮重算均为 0。任务注释与空字段不会单独造成计算缓存失效；发布仍会重新核验完整配置和产物。

## 基线与复现

迁移基线为本地 main 的 `d1481116ad5cca79054a76847af87b5496d253c2`。新旧构建使用同一份来源缓存、Sukka 检出和本地已有的 mihomo v1.19.34 / sing-box v1.14.7，不在对照期间联网刷新来源或解析新版编译器。正式工作流仍使用动态正式版通道。

```sh
python -m pip install -r auto/General/requirements.txt
python -m unittest discover -s auto/General/tests -v
node --test auto/General/rulekit/filter/cidr/operate.test.mjs
python auto/General/examples/run.py
python auto/General/tools/config_reference.py --check
python auto/General/tools/check_independence.py
python auto/General/tools/compare_outputs.py --original <迁移前完整目录> --generated <新完整目录> --strict
```

本机使用隔离环境 `.build/yaml-venv/`，PyYAML 6.0.4。详细报告在 `.build/yaml-migration/`：tests.log、archive-audit.json、final-build.log、final-comparison.json、local-comparison.json；大体积产物和临时脚本不加入 Git。

上线步骤见 [USAGE](USAGE.md)：提交本轮全部活动代码、YAML、归档、文档及工作流变更，再运行完整 GitHub 构建。main 承载源码和产物，rm 继续只镜像工作流入口。本轮本地验证不声称已经完成该次 GitHub 构建或客户端网络验收。

## Zed 编辑器校验补充

用户报告 tasks 目录提示 `Incorrect type. Expected one of array, null.`。公开 SchemaStore 目录将 `**/tasks/*.yaml` / `**/tasks/*.yml` 关联到 Ansible 任务列表，与本项目的单任务对象结构不同。已增加 `.zed/settings.json` 显式关联，以及从实际字段定义生成的 `schemas/task.schema.json`，保持正常类型校验和合法空值。

使用本机 Zed 已安装的 yaml-language-server 2.0.0：先用该目录匹配和数组/null 顶层约束复现同一提示，再同时保留该关联、加入优先级更高的项目 schema。70 份现有任务与模板均为 0 诊断；4 种合法空值场景通过，8 种真实配置错误被拒绝，嵌套目录新增 .yml 正确匹配，pipeline.yaml 不受任务 schema 影响。测试脚本位于 `.build/check_editor_schema.mjs`；本次未操作 Zed 窗口，用户重新加载项目后才会刷新界面诊断。

该补充未修改业务 YAML 或构建算法；config_reference.py 的既有 CI 检查现在同时核对文档和编辑器 schema 是否同步。

## 作者标记配置精简补充

在上述 YAML 迁移与编辑器校验之后，按用户要求调整现有标记清理配置：10 份任务的 7 项长标记改为 `by5ukk4w`、`bysukk4w`、`bysukka`，并移除其中 6 份任务内已被覆盖的 18 条精确删除规则。pipeline 的 mihomo / sing-box 上游入口以同文件 YAML 锚点共享这三个关键词；引擎算法、其他过滤条件、原始快照和归档均未改动。用法和匹配边界见 [USAGE](USAGE.md#高效删除上游作者标记)。

展开配置与修改前快照核对，只有上述预期差异。三个文本类型 DOMAIN / DOMAIN-SUFFIX / DOMAIN-KEYWORD，以及原生 domain / domain_suffix 均通过样例验证：10 个旧标记和新变体全部删除，4 个普通域名样本保留。75 项 Python 回归、全部可运行示例、plan、参数文档及编辑器 schema 同步检查通过。

使用相同缓存、上游检出和编译器完成 full 离线构建：60 个任务、200 个来源、611 个规则文件，213 个标记已编译文件（含缓存和兼容别名）。与本次标记调整前的 `.build/yaml-migration/final/` 逐字节比较，same=611，changed=0，new=0，missing=0。说明当前来源产物保持一致；未来只有仍含上述片段的变体会被命中，不能保证任意改名均可识别。

本轮本地记录在 `.build/marker-cleanup/`：before-config.json、config-and-samples.json、tests.log、examples.log、build.log、comparison.json。

## 推送前最终核对

保留当前任务配置中新增的整类删除：Amazon / Google / Streaming 的 USER-AGENT、PROCESS-NAME，Twitter 的 IP-CIDR，以及 YouTube 的 USER-AGENT、IP-CIDR、IP-CIDR6。YouTube 的 IPv6 删除经用户确认补齐，避免从逐条删除迁移到类型删除时恢复原先已排除的网段。以上按任务生效，不是全局类型删除。

最终离线构建仍为 60 个任务、200 个来源、611 个规则文件、213 个标记已编译文件。与标记精简后的基线逐字节比较为 same=611、changed=0、new=0、missing=0；报告位于 `.build/pre-push-final.log` 与 `.build/pre-push-final-comparison.json`。新类型策略会同时约束未来来源新增的相同类型规则，不能将当前产物相同理解为未来所有输入均等价。

推送前重新通过 75 项 Python 回归、3 项 CIDR 测试、全部示例、归档独立性、参数文档同步及工作流语法检查；188 份旧 JSON 归档完整。Zed 的共享 `.zed/settings.json` 纳入版本控制，70 份任务与模板均为 0 诊断。

本次保留 contains 与 markers 的现有行为，DOMAIN-KEYWORD 之间仍仅判断相等，未加入包含覆盖。完整支持范围以 [CONFIGURATION](CONFIGURATION.md) 的覆盖边界为准。

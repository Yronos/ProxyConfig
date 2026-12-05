# 发布、兼容与仓库维护

本文说明当前维护方式。新增任务和本地调试见 [USAGE](USAGE.md)，缓存及无变化发布见 [ARCHITECTURE](ARCHITECTURE.md#增量构建与无变化发布)。构建是否成功、是否已经发布，以对应提交的 Actions 结果和发布元数据为准，历史验收数字不能代表当前版本。

## main 与 rm 的职责

| 分支 | 保留内容 | 更新方式 |
| --- | --- | --- |
| main | 源码、配置、文档和发布产物 | 开发变更提交到此分支；构建器发布受管理规则 |
| rm | 默认分支的工作流入口及自身 README | 只镜像 main 的 `.github/workflows/` |

从 rm 手动或定时运行 Rules v2 时，工作流明确检出 main；文档检查同样从 main 获取源码。无需向 rm 复制 requirements.txt、脚本、配置或产物。

修改 main 的工作流后，**Sync workflows** 自动串行同步入口；也可手动运行补同步。完成后检查该工作流成功以及两个分支的工作流目录一致。若凭据缺少修改工作流文件的权限，使用具有该权限的账户同步这个目录，保持 rm 的其他文件不变。

迁移或备份分支可在独有提交已经合并、完整发布和入口同步通过后清理。长期保留 main 与 rm 即可，回溯使用 Git 历史中的提交。

## 自动运行与手动发布

Rules v2 每天北京时间 **02:17** 请求一次完整更新，实际开始时间可能受队列影响。main 上匹配工作流路径的代码、配置、共享 requirements.txt、规则 LIST 或 manual 输入变更自动触发验证、完整构建与发布。开发分支 push / PR 只执行 verify。

在 Actions → Rules v2 → Run workflow 选择分支及输入：

| 输入 | 默认 | 含义 |
| --- | --- | --- |
| profile | full | full 执行过滤依赖链；local 仅检查配置允许的本地转换 |
| compile | true | 生成 MRS/SRS |
| upstream | true | 检出并导入 Sukka 上游 |
| publish | false | false 保存预览 artifact；true 尝试发布到 main |
| rebuild | false | true 本轮不读写计算/编译缓存，不改变下载策略 |

完整预览使用 full + compile + upstream + publish=false。正式手动发布选择 main 或 rm，保持前三项并设置 publish=true。开发分支、local、未编译或未导入上游的产物不能正式发布。

若看不到 Run workflow，先确认默认分支 rm 已有包含 `workflow_dispatch` 的工作流，并检查 Sync workflows 的结果；单独把文件推到开发分支不会完成默认分支入口同步。

verify 绿色代表离线检查通过；完整预览还需 build 成功，正式发布还需 publish 成功。出现 artifact 说明产物已上传，不表示已写入正式 rules 目录。无实质变化时 publish 成功但没有新提交是正常结果。

纯 Markdown / docs 变更走 **Rules documentation**，不触发正式规则构建。若设置了分支必需检查，注意纯文档提交不会产生 Rules v2 的检查结果。混合提交按各自匹配路径执行检查。

编译器每轮从官方发布接口解析最新正式版，解析一次后固定本轮版本和附件摘要，再按此身份校验与复用缓存。实际版本见 compiler-lock.json，不在维护文档中固定版本号。

## 发布检查与失败处理

build 和 verify 只有仓库读取权限。完整构建先写入 `.build` 隔离目录；独立 publish job 核对源提交、当前配置、完整任务、文件 SHA-256、编译记录、已审核转换例外和上游提交，成功后才写 main。

发布使用普通 Git 推送。构建期间 main 前进导致旧结果被拒绝时，重新运行整个 Rules v2；不要只重跑旧 publish job 或强推旧包。下载失败、未审核的不支持规则、编译失败或摘要不符都需要先修复，不能发布部分结果。

Rules v2、Anywhere 和 GeoIP 共用 `rules-publish-main` 并发组，正在执行的写入任务不会被新任务中途取消。工作流同步使用自己的串行组。

| 记录 | 用途 |
| --- | --- |
| Actions artifact：`rules-v2-<run_id>-<attempt>` | 本轮完整产物与构建报告；当前工作流保留 14 天 |
| `rules/_meta/build-report.json` | 最近实质发布的输入摘要、源提交、任务统计、过滤/转换损失和文件摘要 |
| `rules/_meta/mihomo-providers.json` | 每个 YAML/MRS 的实际 behavior、是否子集及完整规则路径 |
| `rules/_meta/compiler-lock.json` | 最近发布使用的编译器版本与附件摘要 |
| `rules/_meta/rulekit-manifest.json` | 本流水线拥有的文件及实际摘要，用于精确更新和清理 |

无变化运行仍生成 artifact 报告，但不会为刷新运行时间而重写仓库元数据。需要长期保留某次验收证据时，在 artifact 到期前另行保存。

发布器保护独立输入 LIST、manual 源文件及 Anywhere、GeoIP 文件。旧文件只有属于上轮所有权清单，或属于 compatibility.yaml 的已审核 retired 清单，且实际内容符合旧摘要时才能清理。修改任务或源文件后重新构建，不直接编辑受管理的生成产物。

停用或删除任务时，先移除其他任务对它的 job 引用，再完整预览并检查产物差异。下一轮正式发布会依据所有权清单清理不再生成的文件。

## 订阅路径与转换边界

### mihomo 的完整规则和子集

旧域名 provider 地址可能继续提供 domain 子集；若包含关键词、IP、进程等规则，则另写 `<名称>.full.yaml`，behavior 为 classical。MRS 可能只包含子集，应按 `mihomo-providers.json` 的 `complete` 与 behavior 选择订阅，不能把可编译子集当作全部规则。

历史 Sukka IP 文件曾混入标记域名，旧 MRS 被归类为 domain。`rules/mihomo/sukka/ip/` 下的 ai、apple_services、cdn、domestic、download、lan、neteasemusic、reject、stream、teleproto 使用真实 IP 集合时，客户端 provider 应设置为 **ipcidr**；最终以本轮 provider 元数据为准。带 no-resolve 的完整规则另保留于 .full.yaml，IP 子集的解析控制取决于客户端引用方式。

compatibility.yaml 的 `retired` 记录需要移除的历史文件及 SHA-256。摘要证明待删文件仍是审核过的旧版本，防止误删后来被替换的内容；它不是下载地址、缓存键，也无需随每次构建更新。

历史审核名单包括 `rules/mihomo/sukka/ip/stream_{eu,hk,jp,kr,tw,us}.mrs`、`rules/mihomo/sukka/non_ip/cloudmounter.mrs`、`rules/mihomo/sukka/non_ip/reject-url-regex.mrs` 和 `rules/mihomo/sukka/ip/telegram_asn.mrs`。这些旧二进制只含标记，已退役；telegram_asn 的真实 ASN 规则使用同名 classical YAML。其他集合清理后为空时保留空 YAML，不用假域名填充 MRS。以后上游出现新规则时按实际内容生成，不能把历史退役原因理解为这些集合永久为空。

connectivity_check 只保留 `rules/mihomo/lite/connectivity_check.yaml` 和同目录 MRS。`rules/mihomo/connectivity_check.*` 的重复兼容副本已移除；需要更换地址的订阅使用 lite 路径。

### 原生导入、标记与转换例外

sing-box 原生空集合使用 `rules: []` 编译为空 SRS。原生 JSON 保留逻辑结构，清理标记时不能把 AND/OR 或 invert 条件错误扩大为匹配所有流量。普通任务配置和 pipeline 的原生导入过滤分别生效，具体配置见 [标记清理说明](USAGE.md#高效删除上游作者标记)。

Sukka 原始 TXT 副本和 regional 的 original LIST 保留上游文本及许可信息，可能仍含作者标记；处理后的业务文本、YAML 和 JSON 按各自配置过滤。原始快照只发生已识别的日期注释变化时，仓库可能保留上一次有意义的版本，精确抓取版本在本轮 artifact 中。

config/unsupported.yaml 按目标输出路径列出允许遗漏的完整规则与原因。目前包含 AI、Amazon 的历史 URL-REGEX 例外，源 LIST 仍保留这些规则。新增未审核遗漏会阻止正式构建。明确不需要某类规则时在所属任务 `remove.types` 删除；需要保留源规则但无法等价转换时，审核具体例外，避免全局静默忽略。

详细 DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD、IP 和通配符边界见 [参数参考](CONFIGURATION.md)；统计口径见 [CATALOGS](CATALOGS.md)。构建与格式校验通过后，订阅端仍需用实际 provider 配置确认路由效果。

## 依赖与文档维护

General 与 Anywhere 统一使用根目录 [requirements.txt](../../../requirements.txt)，活动 Python 第三方依赖为 `PyYAML>=6.0.2,<7`。在根目录执行：

```sh
python -m pip install -r requirements.txt
```

依赖版本调整只改这一处。Rules v2 的 verify/build/publish、Rules documentation 和 Anywhere 均从此文件安装；相关工作流包含该文件的触发路径，Anywhere 的 pip 缓存也使用它。修改后运行两个 Python 测试集和文档检查，再检查对应 Actions。

CIDR 的 npm 清单和锁文件仍位于 `rulekit/filter/cidr/`，客户端编译器仍由 install_compilers.py 安装；GeoIP 沿用独立构建。旧 requests/urllib3 依赖表已随历史 Python 实现移除，不应合并进根依赖表。

文档从 [README](../README.md) 进入。使用步骤写 USAGE，字段说明通过 schema 与 config_reference.py 生成 CONFIGURATION，执行流程和缓存写 ARCHITECTURE，公共接口写 API，统计口径写 CATALOGS，发布与清理写本文。config 和 examples 中的 README 保留导航或可运行场景。参数变化时运行 `python auto/General/tools/config_reference.py`，提交同步生成的参数文档和编辑器 schema。

旧部署/验收报告已从当前文档树移除，历史事实仍可通过 Git 查看。例如 `git log --all -- auto/General/DEPLOYMENT.md` 查提交，再用 `git show <提交>:auto/General/DEPLOYMENT.md` 查看当时内容；若所选提交删除了文件，改用其父提交。当前上线状态直接查看对应提交的 Actions 与元数据，避免维护多份逐渐过时的状态报告。

## 历史文件清理与恢复

以下历史文件已从当前目录移除，现役代码、任务及工作流不依赖它们：

| 已移除路径 | 历史内容 |
| --- | --- |
| `auto/legacy-python/` | 旧过滤/转换脚本、旧 General 工具及历史 Python 依赖 |
| `auto/legacy-node/` | 旧 CloudIP/RejectIP JS 与历史 npm 清单 |
| `.github/legacy-workflows/` | 被替代的工作流 |
| `auto/legacy-config/` | 多文件 JSON 配置和示例 |
| `auto/General/docs/legacy-map.json` | 原路径、归档路径、内容摘要和旧任务对应关系 |

这些路径均保存在清理前提交 `26e0eb4bb60920ff6719d121b2f185807c7afb48` 中。普通文件删除及后续提交不会抹除已有 Git 历史。只有提交过的版本能通过 Git 恢复，未提交且未另行备份的改动不在此保证范围内。

在仓库根目录查阅旧映射，或恢复指定目录到工作区：

```sh
git show 26e0eb4bb60920ff6719d121b2f185807c7afb48:auto/General/docs/legacy-map.json
git restore --source=26e0eb4bb60920ff6719d121b2f185807c7afb48 --worktree -- auto/legacy-python auto/legacy-node .github/legacy-workflows auto/General/docs/legacy-map.json
```

只需其中一个路径时，缩短 restore 后的路径列表；旧 JSON 配置同样可指定 `auto/legacy-config` 恢复。此命令恢复文件供查阅，不自动启用旧流程。若本地是没有该提交的浅克隆，应先获取所需历史。也可用 `git log --all -- <路径>` 查找其他历史版本。

`python auto/General/tools/check_independence.py` 仍保留：它只复制活动实现、配置和必要输入，在临时目录执行 plan 与真实 local 构建，可持续检测隐藏依赖。目录清理后运行该工具及 [回归命令](USAGE.md#7-故障定位和清理)。

活动的 `.github/workflows/`、`rulekit/filter/cidr/` 及其依赖、手写规则、必要原始快照、测试和示例仍有用途。`config/compatibility.yaml` 的 retired 清单仍由发布器读取，不能随历史映射一起移除。`.cache` 与 `.build` 是本地运行数据，按 [缓存清理说明](ARCHITECTURE.md#缓存操作与清理) 处理。

## 回退

普通配置回退优先通过新提交恢复已知正常的 YAML 或源文件，再完整构建发布。需要恢复整个历史流水线时：

1. 暂停 Rules v2 发布并等待当前运行结束，避免恢复过程中仍有旧结果写入。
2. 在独立 checkout 检查目标提交，配套恢复当时的代码、配置、依赖和工作流。若从归档版本恢复，先按上节命令取回旧映射，再恢复原运行路径；部分脚本按 `__file__` 推导位置，不能直接在 legacy 目录运行。
3. 离线回归和完整预览通过后，以新提交提交恢复内容。不要强推或重置 main 覆盖其他变更。
4. 同步 main 的 `.github/workflows/` 到 rm，再启用选定的发布流程；不要同时启用新旧规则写入者。

以下为历史定位点，方便查找，不是建议直接上线的版本：

| 阶段 | 提交 |
| --- | --- |
| 公共引擎进一步重构前的正式实现 | `fdd6086864b59143825b4d5d712d3c57a5099079` |
| 旧流水线切换前 main | `ba2442b381a5a090f2fcfd13e78f79265e5260e4` |
| 旧流水线切换前 rm | `d051920db1679b77cb6c40c7e3e6cab23469ceef` |

恢复旧实现可能需要同步调整订阅 URL 和 behavior；先对照目标版本与当前 provider 元数据，再恢复客户端引用。

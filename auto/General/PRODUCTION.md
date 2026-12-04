> 下面部署记录属于 YAML 迁移之前的版本。本轮单文件 YAML 重构的本地验证详情见 [YAML_MIGRATION](docs/YAML_MIGRATION.md)；GitHub 构建与发布状态以对应提交的 Rules v2 运行结果为准。

> 当前公共接口、参数、增量构建及历史归档位置见 [README_V2.md](README_V2.md)。旧 Python/Node 实现已集中至 auto/legacy-python、auto/legacy-node；归档内脚本须恢复原路径才可用于历史回退。

# 正式运行与维护

上一轮公共引擎已完成正式合并与首次发布，实际运行、提交和验收记录见 [DEPLOYMENT.md](DEPLOYMENT.md)。

统一工作流为 **Rules v2**，代码和发布产物位于 `main`。默认分支 `rm` 只承载工作流入口；从 `rm` 手动执行或定时执行时，工作流明确检出 `main`，不要求向 `rm` 复制整套源码。

## 自动运行与手动发布

- 每天北京时间 **02:17** 请求一次完整更新；GitHub 队列可能使实际开始时间延后。
- 修改 `main` 上的新版代码、配置、规则 LIST 或 manual 输入，匹配工作流路径时自动验证、完整构建和发布。
- 开发分支 push / PR 只执行 `verify`。完整验收在 Actions → Rules v2 → Run workflow 中选择开发分支，保持 `profile=full`、`compile=true`、`upstream=true`、`publish=false`。
- 正式手动发布选择 `main` 或 `rm`，保持前三项并设置 `publish=true`。开发分支、local、未编译或未导入上游的产物禁止发布。
- `verify` 绿色只表示离线检查成功；完整运行应检查 `build`，正式发布还应检查 `publish`。

编译器每轮从官方发布接口解析最新正式版，解析一次后固定本轮版本和下载摘要。缓存按此版本复用并重新校验。详情见 `compiler-lock.json`，不会把文档中的测试版本当作永久版本。

## 发布检查与失败处理

构建在 `.build` 下完成。`build` 和 `verify` 只有读取仓库权限；独立的 `publish` job 校验完整任务顺序、配置摘要、文件 SHA-256、编译记录、已审核例外、源码提交及上游提交后才写入 `main`。

发布使用普通 Git 推送；构建期间 main 有新提交时拒绝发布旧结果，重新运行整个 Rules v2 即可。不要只重跑失败的 publish job 或强推旧产物。下载失败、未知不支持类型、二进制编译失败和文件校验失败都不会发布部分结果。

产物既以 `rules-v2-<run_id>-<attempt>` artifact 保存，也发布以下元数据：

| 文件 | 用途 |
| --- | --- |
| `rules/_meta/build-report.json` | 输入摘要、源码/上游提交、任务统计、过滤及转换损失、产物摘要 |
| `rules/_meta/mihomo-providers.json` | 每个 YAML/MRS 的实际 behavior、是否子集和完整规则路径 |
| `rules/_meta/compiler-lock.json` | 本轮实际使用的内核正式版与附件摘要 |
| `rules/_meta/rulekit-manifest.json` | 此流水线管理的文件及摘要；用于下一轮精确更新和清理 |

发布器保留独立输入 LIST、manual 源文件及 `Anywhere`、`GeoIP`。旧文件只有在上轮所有权清单中、或 `config/compatibility.yaml 的 retired` 的审核清单中，且当前内容仍符合旧摘要时才能删除。不要手动修改生成产物；业务修改放入配方或必要的源文件。需要删除某个任务时，删除对应 YAML，下一轮会按所有权清单清理其产物。

## 旧订阅路径的兼容说明

旧 mihomo 域名数据集路径通常继续提供原类型的域名子集；若还有关键词、IP、进程等完整规则，另写 `<名称>.full.yaml`，其 `behavior` 为 `classical`。子集 `.mrs` 不等于完整规则；需要完整语义时使用清单中的 `complete` YAML 地址。

以下旧 mihomo Sukka IP 文件原先混入标记域名，旧 MRS 的实际类型错误地成为 domain。正式版以真实 IP 集合更新同名 YAML/MRS，**订阅者应将这些 provider 的 behavior 改为 `ipcidr`**：

`rules/mihomo/sukka/ip/` 下的 `ai`、`apple_services`、`cdn`、`domestic`、`download`、`lan`、`neteasemusic`、`reject`、`stream`、`teleproto`。带 `no-resolve` 的完整规则另外保留于 `.full.yaml`；IP 子集的解析控制由客户端引用方式决定。

以下 **9 个旧 MRS 仅包含上游标记，没有可用域名规则**，无法生成真实的空 MRS，因此明确退役：

- `rules/mihomo/sukka/ip/stream_{eu,hk,jp,kr,tw,us}.mrs`（六个文件）。
- `rules/mihomo/sukka/non_ip/cloudmounter.mrs`。
- `rules/mihomo/sukka/non_ip/reject-url-regex.mrs`。
- `rules/mihomo/sukka/ip/telegram_asn.mrs`。

前八个保留同名空 YAML，可移除客户端相应 provider 引用；`telegram_asn` 应改为同名 YAML，`behavior: classical`，它保留真实 IP-ASN 规则。不要继续使用已退役 MRS 地址。若上游后续添加可编译内容，流水线会按实际内容生成新文件。

sing-box 原生空集合使用真实 `rules: []` 编译为空 SRS，保持原地址且不匹配流量；不会用假域名填充。原生逻辑结构按条件保留，清理标记时不允许将剩余条件扩大成匹配所有流量。文本中的 `qhimgs?.com` 以限定边界、单标签字符的正则表达。

`config/unsupported.yaml` 仅允许 AI、Amazon 的两条历史 URL-REGEX 在两个客户端目标中各报告一次；原 LIST 仍保留。任何新的不支持规则默认阻止构建。可以在所属配方 `remove.types` 中明确删除不需要的类型，或审核后增加精确例外并说明原因，不能把全局策略改成静默忽略。

15 份区域 `original/*.list` 和 Sukka 原始 `.txt` 下载副本恢复更新；它们刻意保留上游原文及许可信息，可能仍含上游标记。处理后的 YAML/JSON 和业务输出按各自配置清理。根目录 `connectivity_check` YAML/MRS 兼容地址也继续更新。

## 添加规则

复制 `examples/task-template.yaml` 为 `config/tasks/<名称>.yaml`，修改唯一 ID、sources、output 和 convert.outputs，按需填写 filter/remove/add。纯转换使用同一份文件，output 可留空。详细步骤见 [USAGE](docs/USAGE.md)，旧字段映射见 [MIGRATION](MIGRATION.md)。

`remove.types: [USER-AGENT]` 只删除这个任务的全部 USER-AGENT。新配方的 `convert.local` 保持 false，先在开发分支执行完整预览，再合并 main 即可部署，无须新增工作流。

## 旧流程和回退

接管时将已替代的 25 份工作流移至 `.github/legacy-workflows/`，并停用 GitHub 中对应工作流；该目录不会被 Actions 执行。保留原过滤/转换脚本供查阅回退。GeoIP、Anywhere 和工作流同步保留；GeoIP、Anywhere、Rules v2 使用相同发布并发组，且不取消正在执行的任务。

回退前先停用 Rules v2 并等当前运行结束，再从切换前提交恢复所需旧代码/规则和 `.github/workflows`，同步该工作流目录到 `rm`，重新启用旧工作流。提交 ID 和 main/rm 的维护边界见 [USAGE.md](docs/USAGE.md) 第 4 节，不依赖已清理的备份分支名。使用新提交恢复，避免强推或重置覆盖他人的提交。不要同时启用新旧规则发布者。

`sync-workflows.yml` 只同步工作流目录。首次切换会直接同步 main/rm 的入口；之后若镜像 job 因 GitHub 凭据权限拒绝修改工作流文件，需要用有工作流写权限的账户同步这一个目录。main 的源码/产物与 rm 的入口应分开维护。

自动化验证不能替代订阅端的实际网络测试；若使用以上变化的 mihomo provider，请按元数据调整客户端 behavior 和 URL。

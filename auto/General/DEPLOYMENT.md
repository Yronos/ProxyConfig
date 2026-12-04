> 下文是此前已经完成的正式部署记录。本轮 YAML 配置重构的本地验证见 [YAML_MIGRATION](docs/YAML_MIGRATION.md)；GitHub 构建与发布状态以对应提交的 Rules v2 运行结果为准。

> 当前公共接口、参数、增量构建及历史归档位置见 [README_V2.md](README_V2.md)。旧 Python/Node 实现已集中至 auto/legacy-python、auto/legacy-node；归档内脚本须恢复原路径才可用于历史回退。

# Rules v2 正式上线记录

## 2026-12-04：公共方法、增量构建与归档完善版

本次完善已推送 main 并完成 GitHub 正式构建和发布。rm 继续作为默认分支，只同步工作流目录；现有 README 保留，没有复制 main 的源码或规则产物。

| 项目 | 结果 |
| --- | --- |
| 完善版源码提交 | `3e39c379dfdf888896d580a49717ba19cb90f43c` |
| 正式规则发布提交 | `83c79b63b36bb3d9d66ccbdc88484c2e7f417a4d` |
| rm 工作流同步提交 | `7d2f020831b0b58d27cc22f31c9fa4f4946162c7` |
| [Rules v2 正式运行](https://github.com/Yronos/ProxyConfig/actions/runs/47287034494) | verify、build、publish 全部成功 |
| [文档检查](https://github.com/Yronos/ProxyConfig/actions/runs/47287035521) | 成功 |
| [工作流自动同步](https://github.com/Yronos/ProxyConfig/actions/runs/47287034621) | 成功；main/rm 工作流目录完全一致 |

- 本地 63 项 Python 测试、3 项 Node 测试、全部示例、参数表校验和相关工作流 actionlint 通过；不包含历史目录的隔离环境成功生成 70 个文件。
- 36 个归档文件已核对原始内容；旧实现保留于 legacy 目录，当前入口不依赖它们。
- GitHub 完整构建 48 个任务、611 个规则文件，包含 102 个 MRS、111 个 SRS；新增未审核转换遗漏为 0。
- 拉取发布提交后，直接读取 Git blob 核验所有权清单中的 613 个文件（包括发布元数据），SHA-256 全部一致。
- 本轮发布修改 38 个规则和元数据文件，未修改 Anywhere、GeoIP 或源码。使用上游提交 `aa697c16f3c1bb1537ca11c272a24e647eb7c5da`，编译器为 mihomo v1.19.34、sing-box v1.14.7。
- 本地和远程只保留 main、rm。已删除远程的三个 backup 分支及 codex/rules-v2-migration，以及本地的 backup/rules-before-v2-20261203、codex/rules-v2-migration。删除前确认均无独有提交、无未关闭 PR；历史提交仍由 main/rm 保留。

功能范围和限制以 [文件筛选示例](examples/file-filtering/README.md) 为准；本次发布没有新增关键词之间的包含判断，也没有进行真实流量测试。分支职责与历史提交 ID 见 [USAGE.md](docs/USAGE.md) 第 4 节。

## 2026-12-03：首次正式上线

完成时间：2026-12-03（北京时间）。首次正式发布于 23:17:49 完成。

## 提交与运行

| 项目 | 结果 |
| --- | --- |
| 正式源码合并到 main | `7c9f24c46c4aca563fb700a7efc4061a21dec8ff` |
| 首次规则发布提交 | `8ea0ab526c811cff8f2e7f08ad1c9039510cf7ce` |
| rm 正式入口提交 | `c19b0e0e51ed8d406d698edd9bae7a7102702d8f` |
| [完整开发分支预览](https://github.com/Yronos/ProxyConfig/actions/runs/47134807577) | verify/build 成功，发布前校验成功；publish 按配置跳过 |
| [首次正式发布](https://github.com/Yronos/ProxyConfig/actions/runs/47136523597) | verify/build/publish 全部成功 |
| [保留的 Anywhere 工作流](https://github.com/Yronos/ProxyConfig/actions/runs/47136523882) | 在 Rules v2 发布完成后串行运行成功 |
| [main/rm 工作流同步](https://github.com/Yronos/ProxyConfig/actions/runs/47136523897) | 成功；两分支工作流目录 Git tree 一致 |

使用的上游提交为 `44ff7c10325ccf466a2ccce74218135218a2f9ba`。本轮解析及实际编译版本为 mihomo v1.19.34、sing-box v1.14.7；后续运行继续跟随官方正式版。

## 验收结果

- 本地 45 项 Python 测试、3 项 Node 测试、actionlint 通过；GitHub 在 Python 3.11 上重复验证成功。
- 完整构建 48 个任务，611 个规则文件，含 102 个 MRS、111 个 SRS、86 份原始快照。
- 已从 GitHub 拉取发布提交，直接按 Git blob 核验所有权清单内 613 个文件 SHA-256，全部一致；其中包含发布元数据。manual 源文本保留原文件，不纳入发布器所有权。
- 发布提交仅修改规则目录；未修改 Anywhere、GeoIP 或 manual 源文件。仅删除审核清单中的 9 个无有效域名内容的旧 MRS。
- 4 处已说明原因的历史转换例外；0 处新增未审核遗漏。实际客户端配置检查通过，未做真实流量访问测试。

## 切换状态与备份

25 个旧过滤、转换和 Sukka 同步工作流已停用，并移至 main 的 `.github/legacy-workflows/`。当前活动工作流仅保留 Rules v2、GeoIP、Anywhere 和 Sync workflows。旧脚本保留供比较和回退。

首次切换时曾推送以下备份分支；2026-12-04 已确认其提交保留于 main/rm 历史后清理，以下名称仅作历史记录：

- `backup/rules-v2-cutover-20261203`：main，`ba2442b3`。
- `backup/rm-before-v2-20261203`：rm，`d051920d`。
- 更早的 `backup/rules-before-v2-20261203`：`ae66ee90`。

日常维护、新增规则、自动发布时间与回退步骤见 [PRODUCTION.md](PRODUCTION.md)；新增配方模板见 [MIGRATION.md](MIGRATION.md)。

**订阅调整：** 10 个旧 mihomo IP provider 的 behavior 改为 ipcidr；9 个仅含标记的 MRS 已退役，具体清单及替代方式见 PRODUCTION.md。完整混合规则使用清单中的 complete YAML，MRS 可能只是子集。

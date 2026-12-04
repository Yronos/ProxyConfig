> 当前公共接口、参数、增量构建及历史归档位置见 [README_V2.md](README_V2.md)。旧 Python/Node 实现已集中至 auto/legacy-python、auto/legacy-node；归档内脚本须恢复原路径才可用于历史回退。

# Rules v2 正式上线记录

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

切换前备份已推送：

- `backup/rules-v2-cutover-20261203`：main，`ba2442b3`。
- `backup/rm-before-v2-20261203`：rm，`d051920d`。
- 更早的 `backup/rules-before-v2-20261203` 继续保留。

日常维护、新增规则、自动发布时间与回退步骤见 [PRODUCTION.md](PRODUCTION.md)；新增配方模板见 [MIGRATION.md](MIGRATION.md)。

**订阅调整：** 10 个旧 mihomo IP provider 的 behavior 改为 ipcidr；9 个仅含标记的 MRS 已退役，具体清单及替代方式见 PRODUCTION.md。完整混合规则使用清单中的 complete YAML，MRS 可能只是子集。

# 规则处理：单文件 YAML 入口

每项业务只维护 `config/tasks/<名称>.yaml`：来源、筛选、删除、追加、文本输出和客户端转换放在同一份文件。纯转换也使用这个入口，所有普通任务共享相同字段。国家变体任务单列在 `config/regional/`，GeoIP 继续使用独立流程。

新增任务先复制 [完整中文注释模板](examples/task-template.yaml)，再按 [使用步骤](docs/USAGE.md) 修改。不用的可选段和字段可留空或省略；`id` 与至少一个输入源必填。主配置自动发现新增 YAML，无需修改 Python 或工作流。

| 需要做什么 | 阅读 |
| --- | --- |
| 安装、复制模板、调试新任务、命令参数与旧 JSON 字段对照 | [逐步使用](docs/USAGE.md) |
| 查询所有字段、默认值、空值和覆盖边界 | [参数完整参考](docs/CONFIGURATION.md) |
| 查看输入、配置与精确预期输出 | [可运行示例](examples/README.md) |
| 理解目录职责、完整执行顺序、缓存及无变化发布 | [目录与流程](docs/ARCHITECTURE.md) |
| 查看规则数量、主动剔除、转换跳过与下载目录 | [统计目录](docs/CATALOGS.md) |
| 配置 Anywhere 规则来源、本地图标并构建 ARRS | [Anywhere 使用说明](../Anywhere/README.md) |
| 在 Python 中调用公共方法 | [API](docs/API.md) |
| GitHub 发布、订阅兼容、main/rm 维护、仓库清理和历史恢复 | [运行维护](docs/OPERATIONS.md) |

```sh
python -m pip install -r requirements.txt
python auto/build.py --plan
python auto/build.py --config auto/General/examples/pipeline.yaml --offline
```

默认输出位于 `auto/General/.build/current/`，不会覆盖仓库规则。类型删除写在当前任务的 `remove.types`；只转换已有文件时留空 `output`，填写 `convert.outputs`。不需要转换时留空整个 `convert`，不会隐式生成客户端文件。

构建后可打开输出目录内的 `rules/catalog.md`、`rules/mihomo/catalog.md` 和 `rules/sing-box/catalog.md` 查看表格统计与产物链接；完整发布时自动更新仓库同名文件。Anywhere 独立工作流使用相同表格列，GeoIP 保持原有统计形式。

以上命令在仓库根目录执行。General 与 Anywhere 共用根目录的 [requirements.txt](../../requirements.txt)，统一安装 PyYAML；CIDR 的 npm 依赖和客户端编译器仍按需独立安装。

本 README 是统一文档入口。使用、参数、架构、API、统计和运行维护分别由上述主题文档说明；config 与 examples 中的 README 仅用于就近导航或运行示例。旧部署和验收报告可从 Git 历史查看；当前构建、发布状态以对应提交的 Actions 结果和 `rules/_meta/` 为准。

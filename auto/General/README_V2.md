# 规则处理：使用入口

统一入口为仓库根目录的 `python auto/build.py`。来源、过滤、增删和输出配置独立存放；公共方法由 CLI 和 Python API 共用。旧实现集中归档，运行不依赖旧脚本。

## 从这里开始

| 需要做什么 | 阅读 |
| --- | --- |
| 理解目录和完整执行顺序 | [目录与流程](docs/ARCHITECTURE.md) |
| 首次运行、新增规则、预览、工作流及 CLI 参数 | [逐步使用](docs/USAGE.md) |
| 查询所有配置字段、默认值和约束 | [参数完整参考](docs/CONFIGURATION.md) |
| 在 Python 中直接调用公共方法 | [API](docs/API.md) |
| 复制输入、配置并验证预期结果 | [可运行示例](examples/README.md) |
| 理解缓存、日期变化、无变化发布 | [增量构建](docs/INCREMENTAL.md) |
| 查旧脚本对应关系及整体删除条件 | [历史归档](docs/LEGACY.md) |
| 查看本次重构与缓存的实际验证结果 | [验证记录](docs/VALIDATION.md) |
| 查已有正式部署、订阅兼容和回退记录 | [正式运行](PRODUCTION.md) |

```sh
python auto/build.py --plan
python auto/build.py --config auto/General/examples/pipeline.json --offline
python auto/build.py --profile local --offline
```

默认输出位于 `auto/General/.build/current/`，不会覆盖仓库规则。新增应用复制 `examples/new-app` 到 `config/recipes/` 后修改参数；只转换已有文件可复制 `config/convert` 中的映射。详细步骤和预期结果见上表。

类型删除在每个配方自己的 `remove.json` 中配置 `types`，不会对全仓库生效。无实质变化的构建仍生成本轮审计报告，但不为日期或运行编号单独创建发布提交。

本目录 [README.md](README.md) 保留用户原始需求；MIGRATION、DEPLOYMENT、VERIFICATION 和 GITHUB_OUTPUT_REVIEW 保存先前迁移操作与运行记录。当前目录、参数和增量行为以上述文档为准。

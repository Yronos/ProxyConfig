# 已被 Rules v2 接管的工作流

本目录归档旧的过滤、转换和 Sukka 同步工作流，不会被 GitHub Actions 执行。对应 Python 与 Node.js 脚本集中到 `auto/legacy-python/`、`auto/legacy-node/`，仅供比较和历史回退。旧工作流中的脚本路径保持历史原样；恢复时须在独立 checkout 按映射恢复原路径。请勿把旧任务与 Rules v2 同时启用。

整体删除条件与原路径映射见 [历史归档说明](../../auto/General/docs/LEGACY.md)，正式运行和回退步骤见 [PRODUCTION.md](../../auto/General/PRODUCTION.md)。

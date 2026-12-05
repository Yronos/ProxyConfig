# 配置入口

每项普通业务只编辑 `tasks/<名称>.yaml`，纯转换也放在这里。所有任务使用相同字段；不需要的可选操作留空。`regional/` 单列国家变体任务，GeoIP 使用独立构建。

新增任务复制 [完整模板](../examples/task-template.yaml)，修改唯一 id、sources 和输出，再运行：

```sh
python -m pip install -r requirements.txt
python auto/build.py --jobs my-app --plan
python auto/build.py --jobs my-app --output auto/General/.build/my-app
```

命令在仓库根目录执行。详细步骤见 [USAGE](../docs/USAGE.md)，字段与默认值见 [CONFIGURATION](../docs/CONFIGURATION.md)。

| 文件/目录 | 修改时机 |
| --- | --- |
| tasks/*.yaml | 新增或修改普通业务；含所有来源、过滤、增删和转换配置 |
| regional/*.yaml | 修改国家变体任务；仍是一任务一份 YAML |
| pipeline.yaml | 改扫描目录、缓存、并发、全局目标或原生导入 |
| policies.yaml | 改复用预设，当前主要是地区分类表 |
| compatibility.yaml | 改已有订阅的输出类型、兼容别名或退役名单 |
| unsupported.yaml | 审核无法等价转换的具体规则及原因 |
| compilers.yaml | 改编译器官方来源；保持动态正式版通道 |

后五份属于共享构建设置，无需为每个任务复制。旧 JSON 配置已移除；如需对照旧配置，见 [字段迁移表](../docs/USAGE.md#旧-json-配置字段对照) 和 Git 历史。

Zed 请打开仓库根目录，以加载 `.zed/settings.json` 的项目关联。该设置使用自动生成的任务 schema，防止 tasks 目录被识别成 Ansible；允许本仓库约定的可选空字段。错误说明见 [USAGE](../docs/USAGE.md#zed-提示-expected-one-of-array-null)。

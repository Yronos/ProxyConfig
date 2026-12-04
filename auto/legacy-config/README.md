# 历史 JSON 配置归档

`json-v2/` 保存单任务 YAML 重构之前的活动 JSON 配置与多文件示例。旧文件原样移动，供对照和历史回退；它们不在当前 pipeline 的扫描目录中，修改这里不会影响正式任务。

| 原位置 | 归档位置 | 当前入口 |
| --- | --- | --- |
| auto/General/config/recipes/ | json-v2/config/recipes/ | auto/General/config/tasks/*.yaml；国家变体在 config/regional/ |
| auto/General/config/convert/ | json-v2/config/convert/ | 同一个 config/tasks/ 目录 |
| auto/General/config/*.json | json-v2/config/*.json | 同名 YAML 全局配置 |
| auto/General/examples/new-app/ | json-v2/examples/new-app/ | examples/tasks/example-app.yaml、examples/task-template.yaml |
| auto/General/examples/pipeline.json | json-v2/examples/pipeline.json | examples/pipeline.yaml |
| auto/General/examples/file-filtering/pipeline.json、recipes/ | json-v2/examples/file-filtering/ 下相同路径 | examples/file-filtering/pipeline.yaml、tasks/*.yaml |

活动代码保留旧 JSON 读取兼容，归档自身不是可直接运行的备用目录。恢复旧版应在独立 checkout 将文件放回原位置，搭配对应的代码和工作流；新旧任务不能同时扫描以免输出冲突。

删除本目录不影响当前 YAML 构建。删除前可运行 `python auto/General/tools/check_independence.py`，并按 [LEGACY](../General/docs/LEGACY.md) 完成完整预览和正式发布确认。当前迁移结果见 [YAML_MIGRATION](../General/docs/YAML_MIGRATION.md)。

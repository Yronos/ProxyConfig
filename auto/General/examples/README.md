# 可复制的 YAML 模板与可运行示例

日常从 [task-template.yaml](task-template.yaml) 复制一份到 `config/tasks/<名称>.yaml`。模板显示普通任务所有字段，逐项写明中文含义和默认值；只填写需要的操作。国家变体和 CIDR 段默认留空，启用方式见参数表。

## 一次验证全部示例

在仓库根目录执行；Windows 控制台乱码时用 `python -X utf8`。

```sh
python -m pip install -r auto/General/requirements.txt
npm ci --prefix auto/General/rulekit/filter/cidr --ignore-scripts --no-audit --no-fund
python auto/General/examples/run.py
```

没有 Node.js 时用 `python auto/General/examples/run.py --no-cidr`，只跳过真实 CIDR 运算。示例离线执行，逐条核对预期内容，结果不同就失败；本目录不在正式扫描范围。

## 选择相近的例子

| 需要做什么 | 单文件入口 | 如何使用 |
| --- | --- | --- |
| 从空白开始新增业务 | [task-template.yaml](task-template.yaml) | 复制到 config/tasks，改 id、输入和输出 |
| 合并、删除类型与规则、手工添加并转换 | [tasks/example-app.yaml](tasks/example-app.yaml) | 使用本目录 pipeline.yaml 离线运行 |
| 对已有 LIST 做纯转换 | [正式 ProxyUS 任务](../config/tasks/proxyus.yaml) | output 留空，填写 convert.outputs；其余操作按需填写 |
| 按多个文件精确删除、覆盖提取、按规则增删 | [file-filtering](file-filtering/README.md) | 7 个单文件任务、输入和精确预期结果 |
| IP 差集与交集 | [CloudIP 任务](../config/tasks/cloudip-aliyun.yaml)、[RejectIP 任务](../config/tasks/rejectip.yaml) | 启用 cidr.operation，输入及参照使用 format=cidr |
| 按数量阈值删除国家变体 | [区域任务](../config/regional/regional-loon-google.yaml) | regional.preset 引用共享地区表，其余字段可覆盖预设 |

```sh
python auto/build.py --config auto/General/examples/pipeline.yaml --plan
python auto/build.py --config auto/General/examples/pipeline.yaml --offline
```

上述示例读取 `input.list`，写入 `.build/example/`。查看 `build-report.json` 和两个客户端的 `examples/ExampleApp` 结果。新增正式任务时不复制示例 pipeline；默认 pipeline 会自动发现 config/tasks 下的新 YAML。

## 公共算法场景

`scenarios.json` 是 Python API 的测试输入与预期集合，不是需要用户拆分维护的生产配置。每项有中文说明、input、可选 format/references、policy 和 expected。运行器还验证依赖任务、原生 JSON 导入及缓存复用。

| 场景 | YAML 任务对应位置 | 预期行为 |
| --- | --- | --- |
| merge-dedupe | filter 留空 | 精确去重，规范 IP，保留 no-resolve |
| merge-disabled / merge-opt-in | filter.merge_covered | 默认不做覆盖合并；显式 true 才移除被现有规则完整覆盖的项 |
| remove-types | remove.types、add.rules | 删除 USER-AGENT，追加也不能恢复 |
| add-priority | remove.rules、add.rules、filter.sort | 添加默认可恢复普通排除项，最后排序 |
| respect-exclusions | add.overrides_exclude=false | 追加项仍受普通排除条件限制 |
| coverage | references、filter.mode=uncovered | 删除被后缀覆盖的域名，保留标签边界外域名 |
| suffix-allow | sources.format=domainset、filter.suffixes | 按后缀筛选；新用法也可用 filter.coverage |
| regional | regional 下的阈值和地区分类列表 | 达到阈值的区域变体被删除，通用域保留 |
| rewrite-and-markers | remove.markers、filter.suffix_to_domain | 清理标记，并把指定后缀项改为精确域名 |

API 的 `drop_types/remove/remove_coverage/remove_contains/remove_markers/add/add_overrides_exclude` 对应 YAML 的 `remove.types/remove.rules/remove.coverage/remove.contains/remove.markers/add.rules/add.overrides_exclude`。直接调用 API 的代码见 [API](../docs/API.md)，日常任务不必使用这些内部字段。

CIDR 示例用 `192.0.2.0/24` 和参照 `192.0.2.0/25`：difference 输出 `192.0.2.128/25`，intersection 输出 `192.0.2.0/25`。这会拆分网段，普通 coverage 则只选择完整的源规则。

字段完整表见 [CONFIGURATION](../docs/CONFIGURATION.md)，安装、调试、预览和部署步骤见 [USAGE](../docs/USAGE.md)。

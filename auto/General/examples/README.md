# 可运行示例

在仓库根目录执行，Windows 控制台如有乱码使用 `python -X utf8`。这些配置不在默认扫描目录内，不会自动加入正式规则发布。

## 一次验证全部场景

```sh
npm ci --prefix auto/General/rulekit/filter/cidr --ignore-scripts --no-audit --no-fund
python auto/General/examples/run.py
```

没有 Node.js 时运行 `python auto/General/examples/run.py --no-cidr`，只跳过两项真实 CIDR 运算。其余场景全部离线执行，脚本发现结果与 expected 不同就返回失败。

README 新增的文件筛选、规则添加、覆盖保留/删除及类型删除需求提供独立配方、源文件和精确预期结果，见 [file-filtering](file-filtering/README.md)。该示例也由 run.py 自动验证。

## 配方文件示例

`new-app/` 中的 job/filter/remove/add/convert 是五个独立入口；参数完整表见 [CONFIGURATION.md](../docs/CONFIGURATION.md)。

```sh
python auto/build.py --config auto/General/examples/pipeline.json --plan
python auto/build.py --config auto/General/examples/pipeline.json --offline
```

输入为 `input.list`，输出位于 `.build/example/`。检查 `build-report.json` 中删除/追加数量，再查看 `rules/mihomo/examples/ExampleApp.yaml` 和 `rules/sing-box/examples/ExampleApp.json`。

添加到正式配置时复制整个 `new-app` 目录到 `config/recipes/my-app`，修改 `job.id`、`sources`、`output` 和 `convert.outputs`。主配置自动发现，无需编辑 Python 或 workflow。来源是已有文件且只想转换时，复制 `config/convert/ProxyUS.json` 到该目录的新文件，修改 source 与 outputs 即可。

## 输入、配置、预期结果

`scenarios.json` 是可直接修改的完整场景集合。每项包含 `id`、中文 `description`、输入 `input`、可选 `format/references`、过滤策略 `policy` 和精确的 `expected` 列表。执行命令统一是上面的 run.py。

| 场景 | 修改的参数 | 预期行为 |
| --- | --- | --- |
| merge-dedupe | 空 policy | 合并重复域名，规范 IP，保留 no-resolve |
| merge-disabled / merge-opt-in | merge_covered | 默认只精确去重；显式开启才移除被已有后缀完整覆盖的项 |
| remove-types | drop_types、add | 删除所有 USER-AGENT，追加也不能恢复 |
| add-priority | remove、add、sort | 添加可恢复普通排除项，最终排序 |
| respect-exclusions | add_overrides_exclude=false | 追加项仍被精确排除 |
| coverage | references、mode=uncovered | 删除被后缀覆盖的域名，保留边界外域名 |
| suffix-allow | format=domainset、suffixes | 仅保留指定后缀 |
| regional | threshold 与四个区域列表 | 达到阈值的区域变体被删除，通用域保留 |
| rewrite-and-markers | remove_markers、suffix_to_domain | 清理标记，把指定后缀项改成精确域名 |

`policy` 使用公共 API 的内联字段，复制到配方时请按下表分开放置：

| 场景 policy 字段 | 配方位置 |
| --- | --- |
| drop_types | remove.json 的 types |
| remove | remove.json 的 rules |
| remove_contains / remove_markers | remove.json 的 contains / markers |
| remove_coverage | remove.json 的 coverage |
| add / add_overrides_exclude | add.json 的 rules / overrides_exclude |
| mode、sort、suffixes、suffix_to_domain、区域字段 | filter.json 中同名字段 |

## CIDR

run.py 中调用 `cidr_operate` 的输入为 `192.0.2.0/24`，参照为 `192.0.2.0/25`：difference 期望 `192.0.2.128/25`；intersection 期望 `192.0.2.0/25`。这是集合运算，不能用简单的包含判断代替交集。

配方写 `kind: "cidr"`、`operation: "difference"` 或 `"intersection"`，sources/references 中的纯 CIDR 文本指定 `format: "cidr"`。可参考正式的 `config/recipes/cloudip-aliyun/job.json` 和 `rejectip/job.json`。这些 URL 是实际网络源，本地场景只用测试网段。

## 依赖、独立转换和原生 JSON

run.py 的临时配置完整展示这些入口：输入 `a.test` 与 `b.test`，base 删除 b，dependent 使用 `{"job":"base"}`，两者 JSON 均只含 a；独立转换删除 a，只输出 b；manual 原生 JSON 保持其结构。脚本会核对三个结果。

该临时配置连续构建两次，要求文件摘要完全一致、第二轮过滤 built 为 0。日期变化、依赖失效、编译器变化和损坏缓存的进一步可运行验证：

```sh
python -m unittest discover -s auto/General/tests -p test_incremental.py -v
python -m unittest discover -s auto/General/tests -p test_production.py -v
```

Python 直接调用的最小代码及全部函数参数见 [API.md](../docs/API.md)。实际发布及工作流各输入见 [USAGE.md](../docs/USAGE.md)。

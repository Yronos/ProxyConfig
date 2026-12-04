# 增量构建与无变化发布

## 两类指纹

本轮报告的 `inputs` 保存实际读取文本的 SHA-256，供审计追溯。计算缓存使用解析后的有序规则（类型、值、选项）和有效策略，不把运行时间、GitHub run ID 或说明文字当作规则变化。

过滤和转换的指纹包含相关实现文件内容。修改实现会失效缓存；只修改说明文档或任务描述不会触发无关重算。依赖任务以输出规则参与下游指纹：上游配置改变但结果相同，下游可继续复用。

编译缓存还包含目标客户端、实际编译器文件 SHA-256、版本输出、平台、所有有效命令参数和转换输入。每轮仍检查 latest-stable，版本更新后重新编译对应产物。安装器缓存和产物缓存是不同层次。

缓存缺失、版本不符、JSON 损坏、条目摘要不符或二进制摘要不符时重新生成；不会为了命中率绕过校验。缓存可随时删除，不能把缓存视为备份。

## 日期变化的边界

计算阶段使用已解析规则，所以普通来源注释不影响过滤结果。发布快照和原生规则时，仅忽略整行已知日期注释字段：`Last Updated`、`Updated`、`Generated at`、`Generated on`、`更新时间`、`更新日期`、`生成时间`，值须是受支持的 ISO 日期/时间。

不会忽略许可证、来源 URL、未知注释字段、规则中的日期、正则、选项、大小写敏感值或有意义的顺序。没有通过精确格式识别的变化仍按真实变化处理。

原始快照仅改变以上日期时，仓库保留最近一次有意义发布的原文；Actions 本轮产物保留实际抓取版本。若同一轮其他文件需要发布，发布报告会记录 `publication.retained_date_only`，并将发布文件摘要调整为仓库实际保留的字节。

因此仓库 original 快照代表“最近一次有实质变化的发布版本”，不承诺每次抓取都与上游逐字节相同。需要本次精确原文时使用本轮 Actions artifact。

## 两类报告

| 位置 | 含义 | 无变化时是否更新 |
| --- | --- | --- |
| Actions artifact / `.build/current/build-report.json` | 本轮运行的输入、源提交、编译器、完整文件、缓存统计和耗时 | 每轮生成 |
| `rules/_meta/build-report.json` | 最近一次正式发布记录 | 否 |
| `rules/_meta/compiler-lock.json` | 最近一次发布所用编译器 | 版本/附件等发布属性变化时更新 |
| `rules/_meta/rulekit-manifest.json` | 最近发布的文件所有权与实际摘要 | 实质发布时更新 |

只改变运行编号、检查时间或上游提交号，不能单独触发提交。编译器变化、产物内容/路径变化、provider 行为变化、转换例外变化和受管理文件退役仍会触发发布。无变化判断在完整包校验之后，缺文件或坏摘要不会被跳过。

## 操作

```sh
# 第二次运行应出现大量 reused，规则文件摘要相同
python auto/build.py --config auto/General/examples/pipeline.json --offline
python auto/build.py --config auto/General/examples/pipeline.json --offline

# 忽略计算和编译缓存，便于比较；下载策略保持配置中的设置
python auto/build.py --config auto/General/examples/pipeline.json --offline --rebuild
```

`incremental.enabled=false` 为配置层关闭计算缓存；`--rebuild` 是单轮覆盖。两者均不读写计算缓存。需要联网重新检查来源时设置 `network.cache_ttl_seconds=0`，不要同时使用 `--offline`。

`network.conditional_requests=true` 在缓存过期后发送 ETag/Last-Modified。304 复用经过摘要校验的原文；即使上游 200 返回相同内容，也更新检查时间，避免每次都重新下载。必要下载失败仍终止，不静默使用过期内容。

缓存目录占用随不同历史内容增加，可在确认无构建运行时删除 `.cache/artifacts/`，下一轮会重建；删除 `.cache/sources/` 后离线构建将缺少远程来源。不要删除 `.build` 中仍需审核的产物。

## 工作流开销

规则运行恢复来源及计算缓存，保留完整产物上传和受限发布。local 模式不安装 Node.js；full 的 CIDR 组件仍使用独立锁定的 npm 依赖。编译器已缓存时验证现有文件，不重复下载。

纯 Markdown / docs 变更由 `Rules documentation` 检查参数表和纯 Python 示例，不触发正式规则构建。代码、配置、运行示例和规则源变化仍走 `Rules v2`。混合提交会按匹配路径执行各自检查。

当前并未跳过整台 runner 或所有依赖安装；节约主要来自重复过滤、转换、MRS/SRS 编译和无效 Git 提交。真实统计见每轮 `incremental`（built/reused）和 `elapsed_seconds`，不使用固定提速承诺。

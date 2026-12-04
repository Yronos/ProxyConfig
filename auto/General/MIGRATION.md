> 当前公共接口、参数、增量构建及历史归档位置见 [README_V2.md](README_V2.md)。旧 Python/Node 实现已集中至 auto/legacy-python、auto/legacy-node；归档内脚本须恢复原路径才可用于历史回退。

# 使用、GitHub 测试与正式切换

本文件针对当前仓库的改写版，配合 `README_V2.md`（配置和处理语义）及 `VERIFICATION.md`（实际验证记录）使用。目录名为 `auto/General/`。

## 1. 当前可以做到什么

| 事项 | 当前状态 |
| --- | --- |
| 在 `config/recipes/` 新增配方目录 | 自动发现；无需修改主配置、Python 或工作流 |
| 在 `config/convert/` 新增文本转换配置 | 自动发现；无需修改转换脚本 |
| 每个配方独立增删和按类型删除 | 已实现；类型列表写在该配方的 `remove.json.types` |
| 转换到 mihomo YAML/MRS、sing-box JSON/SRS | 已实现，受目标格式的表达能力限制 |
| GitHub push / PR 验证 | 已配置测试、配置检查和已有本地规则转换 |
| GitHub 手动全量构建、编译和导入上游 | 已配置；完整验收检查 build 和 publish |
| 自动更新官方正式版编译器 | 每次启用 compile 都解析正式版并核验缓存 |
| 定时生成并发布到仓库 `rules/` | 已实现；main 更新及每天北京时间 02:17 完整构建后发布 |
| 整个旧仓库完全替换 | 已接管覆盖的过滤、转换和 Sukka 同步；独立流程及兼容差异见 PRODUCTION.md |

开发分支用于预览，main 的相关修改会触发正式构建发布。verify 成功只代表离线检查；完整运行与订阅迁移说明见 [PRODUCTION.md](PRODUCTION.md)。

## 2. 新增一个需要增删过滤的规则

推荐复制 `auto/General/examples/new-app/` 整个目录到 `auto/General/config/recipes/my-app/`。也可以复制现有配方，但必须检查其依赖、旧业务名单、是否禁用，以及 `local` 设置，避免把其他应用的条件一并带入。

所有 JSON 使用 UTF-8；可以填写 `description` 说明，不能添加 JSON 注释或尾逗号。配方目录名称用于管理，任务由 `job.json.id` 标识，两者建议保持一致。

### job.json：唯一 ID、输入和输出

```json
{
  "id": "my-app",
  "sources": [
    {"path": "auto/General/examples/input.list", "format": "rules"}
  ],
  "references": [],
  "output": "rules/lite/MyApp.list",
  "targets": ["mihomo", "sing-box"]
}
```

上例使用仓库自带示例输入，可以先运行再替换成实际规则来源。输入三选一：

- 本地文件：`{"path": "rules/MySource.list", "format": "rules"}`。
- 远程文本：`{"url": "https://example.com/MySource.list", "format": "rules"}`，替换成实际可访问地址。
- 本轮另一个任务的结果：`{"job": "google"}`，会先构建依赖；读取的是统一规则对象，无须重复填写格式。

`format` 可取 `rules`、`domainset`、`cidr`、`auto`，含义见 README。普通 YAML payload 或原生 sing-box JSON 不能当作这些文本格式输入，需要按 `manual` / `upstream` 的原生路径处理。

输入路径以仓库根目录为准；不要用 `../../../` 相对配方目录定位。输出以本轮隔离构建目录为准，普通任务使用 `rules/...` 路径并带 `.list` 等扩展名。输入本地文件若与某个任务的 `output` 相同，full 模式会自动建立依赖；不要让任务读自己的输出。

`id` 和 `output` 必须与其他任务不同。复制后若保留了 `enabled: false`，默认全量构建不会执行它。

### filter.json：过滤模式

```json
{
  "mode": "exact",
  "sort": true
}
```

没有参照规则时，exact 模式执行去重、自定义删除和添加。需要依赖列表排除、域名覆盖、区域变体或后缀策略时，选用 README 中对应模式。按类型删除统一放到下一份配置中。

### remove.json：删除规则或整个类型

```json
{
  "types": ["USER-AGENT"],
  "rules": ["DOMAIN,obsolete.example"],
  "contains": ["tracking.example"],
  "markers": []
}
```

`types` 删除当前配方的全部 USER-AGENT 规则，无须逐条列出 InstantVideo、Prime Video 等值。也可配置多个类型。`rules` 按类型和值精确删除；其中 `*` 作为规则值的一部分原样比较，不是通用模式匹配；`contains` 按不区分大小写的子串匹配。任一删除条件命中即可删除。

条件只应用到当前配方；其他配方独立读取同一源文件时不受影响。明确依赖当前配方结果的下游任务会自然使用过滤后的结果。

### add.json：添加规则

```json
{
  "rules": ["DOMAIN-SUFFIX,manual.example"],
  "overrides_exclude": true
}
```

默认手工添加可覆盖普通排除条件，但始终受本配方 `remove.json.types` 约束。不需要新增规则时可以省略整个文件。

### convert.json：目标文件名称

```json
{
  "local": false,
  "outputs": {
    "mihomo": "rules/mihomo/lite/MyApp",
    "sing-box": "rules/sing-box/lite/MyApp"
  }
}
```

目标路径**不带扩展名**，流水线自动添加 `.yaml/.mrs/.json/.srs`。转换源自动使用同目录 `job.json.output`。

新配方保持 `local: false`，因为仓库中还没有它的旧生成文件。full 模式始终可以使用本轮生成的结果。只有确实要让 local 模式转换仓库已有的对应输出文件时才设为 true；local 模式不会重新执行这个配方的 remove/add/filter。

仅需要一个客户端时，同时收窄 `job.json.targets` 和 `convert.json.outputs`。如果全局启用了两个客户端，仅在 outputs 中填写一个，并不会关闭另一个客户端的默认路径转换。`--target` 可以临时限制本次构建目标。

这些配方面向当前支持的 mihomo / sing-box 格式。新增一种完全不同的客户端格式仍需要实现并注册适配器。

### 验证新增配方

从仓库根目录执行：

```sh
python auto/build.py --plan
python auto/build.py --jobs my-app --output auto/General/.build/my-app
```

结果位于 `.build/my-app/rules/...`。`--jobs` 会包括依赖，但不会包含不相关的独立转换、手写文件。当前输入全部本地时可加 `--offline`；使用远程输入且尚无缓存时不要加。

本节五份 JSON 已从文档中提取并实际运行验证：示例输入 7 条规则，最终保留 5 条（keep.example、service.example、manual.example，以及两条 IP 规则），生成两个客户端的文本产物。这里仅按类型删除 USER-AGENT；与 README 中同时删除 IP 类型的模板示例不同。

先检查 `build-report.json` 的任务输出数、`type_removed`、`add_type_removed`、`unsupported`，再用 README 的安装步骤准备正式版内核并加 `--compile` 验证。若任务涉及 CIDR 集合运算，还需要先安装独立 Node 依赖。

省略 filter/remove/add/convert 任一可选文件均可。不要在扫描目录内另存一份带 `job.json` 的备份，否则它也会被发现；将备份放到扫描目录外。

## 3. 只新增一个现有文本文件的转换

在 `auto/General/config/convert/` 复制 `Bahamut.json` 为 `MyExistingRules.json`，修改 source 和两个输出。例如使用已经存在的示例文本：

```json
{
  "source": {
    "path": "auto/General/examples/input.list",
    "format": "rules"
  },
  "outputs": {
    "mihomo": "rules/mihomo/MyExistingRules",
    "sing-box": "rules/sing-box/MyExistingRules"
  },
  "filter": {"drop_types": ["USER-AGENT"]}
}
```

然后执行：

```sh
python auto/build.py --profile local --offline --output auto/General/.build/local-preview
```

这是格式转换，只执行此配置自己的 filter；示例明确删除不需要的 USER-AGENT，以通过默认严格转换。需要通过 remove.json 等维护独立名单时，使用第 2 节的 recipes 形式。

需要 USER-AGENT 的应用仍可使用保留它的源 LIST；两个目标无法表达该类型时不能宣称完整保留其语义。

独立转换默认参与 local 与 full 构建。若新增的是远程 URL，设置 `"local": false`，让 GitHub 的离线本地验证跳过它，在手动 full 构建中验证。没有设置时，离线验证会因不存在对应远程缓存而失败。

不要把配方目录中的 convert.json 单独复制到这个目录：独立转换必须包含 source，而配方内的转换源是自动推导的。避免重复的输出路径。此目录递归扫描所有 `.json`，不要放 JSON 备份或其他用途的配置。

## 4. GitHub 验收与正式部署

1. 提交 auto/build.py、General 的源码/配置/测试/文档、两个适配器及工作流。不要提交 .build、.cache、node_modules 或下载的内核。
2. 推送开发分支，等待 verify 通过。
3. Actions → **Rules v2** → Run workflow，选择开发分支，full + compile + upstream，publish=false。检查 build 成功和完整 artifact。
4. 审核 build-report.json 的类型数量、显式转换例外，及 mihomo-providers.json 的 behavior、subset、complete。
5. 合并到 main；相关改动自动完整构建发布。也可手动选择 main/rm 并设置 publish=true。禁止从开发分支发布。
6. 检查 publish 成功、main 上的规则更新提交和 rules/_meta；新增配方无须再增加工作流。

默认分支 rm 提供手动/定时入口，执行时检出 main。main/rm 工作流目录的同步、调度和失败重跑说明见 [PRODUCTION.md](PRODUCTION.md)。

## 5. 已覆盖范围与旧内容清理

原过滤业务由 48 个默认配方承接，含地区、non-ip、domainset、CloudIP/RejectIP；黑名单版本仍是可选任务。原文本转换、手写文件编译及 Sukka 同步由同一构建编排处理。旧 CLI 的任意 URL 批处理/merge 需表达为多来源配方，并非同名命令参数。

15 份 regional original LIST 和 Sukka 原始 TXT 继续输出；业务配置与处理逻辑分离。已替代的 25 份工作流归档到 `.github/legacy-workflows`，保留旧脚本以便回退。GeoIP、Anywhere、工作流同步继续保留，必要的输入文件及 manual 源文件必须保留。

原 MRS 可能只包含标记或域名子集，不能把“编译成功”理解为完全等价。正式版为兼容路径提供 .full.yaml、明确 10 个 ipcidr behavior 变更及 9 个仅含标记的 MRS 退役清单，详见 PRODUCTION.md。客户端按清单调整；不要整目录删除 rules 或恢复同时运行新旧工作流。

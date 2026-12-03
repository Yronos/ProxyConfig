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
| GitHub 手动全量构建、编译和导入上游 | 已配置；需要实际运行 Actions 验收 |
| 自动更新官方正式版编译器 | 手动构建勾选 compile 时，每轮解析正式版并核验缓存 |
| 定时生成并发布到仓库 `rules/` | **尚未启用**；当前只生成隔离产物并上传 artifact |
| 整个旧仓库完全替换 | **尚不具备这一结论**；覆盖范围和差异见第 5 节 |

目前可推送做预览测试。提交新版源码不会自动切换现有规则 URL，也不会自动停掉旧工作流。push / PR 的验证成功不代表远程源完整构建、二进制编译、上游同步和发布均已验证。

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
  }
}
```

然后执行：

```sh
python auto/build.py --profile local --offline --output auto/General/.build/local-preview
```

这是格式转换，不执行其他配方的增删逻辑；示例中客户端不支持的类型会出现在报告中。需要通过 remove.json 等维护独立名单时，使用第 2 节的 recipes 形式。

本节 JSON 也已实际运行验证：两种客户端产物均生成，示例 USER-AGENT 在两个目标各报告一次不支持。这是预期的报告行为，不是完整保留该源规则语义。

独立转换默认参与 local 与 full 构建。若新增的是远程 URL，设置 `"local": false`，让 GitHub 的离线本地验证跳过它，在手动 full 构建中验证。没有设置时，离线验证会因不存在对应远程缓存而失败。

不要把配方目录中的 convert.json 单独复制到这个目录：独立转换必须包含 source，而配方内的转换源是自动推导的。避免重复的输出路径。此目录递归扫描所有 `.json`，不要放 JSON 备份或其他用途的配置。

## 4. 推送 GitHub 做测试

### 需要提交的新版文件

- `auto/build.py`。
- `auto/General/rulekit/`、`config/`、`tests/`、`tools/`、`examples/` 和新增说明文档。
- `auto/General/.gitignore`。
- `auto/mihomo/`、`auto/sing-box/`。
- `.github/workflows/rules-v2.yml`。

这些目前是本地新增内容，推送前检查它们已被纳入提交。`.build/`、`.cache/`、node_modules 和 Python 缓存均由忽略规则排除；不需要推送下载的内核、本地测试产物或 HTTP 缓存。旧文件在对比阶段保留。

先在测试分支推送源码。当前 workflow 的 push / PR 路径包括以上代码和配置目录：

1. `verify` 安装 Python/Node、验证配置、执行 Python 与 Node 测试。
2. 运行 `--profile local --offline`，转换仓库现有文件。
3. 不查询远程规则，不编译 MRS/SRS，不执行新增配方的过滤链；该 job 当前也不上传本地转换产物。

### 手动完整验收

在 GitHub Actions 中运行 **Rules v2 (preview)**：

- `profile: full`：重新执行默认全部过滤任务与转换。
- `compile: true`：解析最新正式版、安装或校验缓存并实际编译。
- `upstream: true`：同时检出 Sukka 并导入其两个客户端目录；若暂不迁移旧 Sukka 同步流程，可以先不启用。

`workflow_dispatch` 的手动运行入口要求默认分支包含工作流文件；先只在测试分支创建文件时，手动入口可能尚不可见。准备好后把这份只读预览工作流及其对应源码纳入默认分支，再选择要测试的分支运行。不要只复制 YAML 而遗漏其脚本。

仓库目前的 `sync-workflows.yml` 会在 main 的工作流目录变更时同步整个目录到 rm 分支，**只同步工作流文件，不同步新版 auto 代码**。推送到 main 前要明确 rm 的安排：同步相应源码，或在后续切换中让镜像流程排除这个新工作流。当前改写未修改旧镜像逻辑。

成功的手动构建会上传 `rules-v2-<run_id>-<attempt>` artifact，保留 14 天。下载后检查：

- `rules/`：本轮生成的规则文件。
- `build-report.json`：任务、输入及输出摘要、编译器实际版本、不能转换的规则。
- `mihomo-providers.json`：YAML 的 behavior、MRS 路径及 subset 标记。
- `compiler-lock.json`：本轮解析的正式版与附件摘要，仅启用编译时产生。

可在本地对解压目录执行：

```sh
python auto/General/tools/compare_outputs.py --generated auto/General/.build/github-output --report auto/General/.build/github-comparison.json
```

把 `--generated` 改为实际解压目录，确保该目录直接包含 rules 子目录。比较器只检查本次生成的对应文件，不会判断哪些旧文件可以删除，也不是客户端语义等价证明。

需要审核不能转换的规则、规则数量突变、行为类别及客户端实际加载。默认 `unsupported: "report"` 会报告但不中止；要严格失败，可在主配置中改为 `"error"`。旧配置本来存在不能转换的条目，设为 error 前需先决定其保留或剔除策略。

## 5. 替换范围和必须确认的差异

| 旧流程 | 新版对应入口 | 切换说明 |
| --- | --- | --- |
| AI、Amazon、CDN、Cloudflare、Connectivity Check、Discord、Domestic、Facebook、GitHub、Global、Google、Lan、Microsoft、Reddit、Streaming、Twitter、YouTube 的旧过滤脚本 | 对应业务 recipes；facebook 对应旧 filter-meta 工作流 | 业务输入与增删名单已迁移；以实际 full 输出及报告验收 |
| `filter_countries.py` | 15 个 regional 配方、5 个 non-ip 配方及共用 policies | 处理结果已迁移；**不再向 rules/*/original/ 写下载副本**，输入在缓存及报告中追溯 |
| `filter_adavenue.py`、`filter_reject_desktop.py` | adavenue、reject-desktop | 已纳入默认流水线，旧仓库没有同名独立工作流 |
| `filter_reject_white.py`、`filter_reject_black.py` | reject-white、reject-black | white 默认启用；black 默认禁用、输出独立路径，按需显式运行 |
| `filter_cloudip.js`、`filter_rejectip.js` | cloudip-*、rejectip，公共 Node CIDR 组件 | 差集/交集实现已验证；RejectIP 文件名去掉空格，引用方需更新 |
| `convert_ruleset.py` 默认 domainset 任务 | domainset-apple_cdn/cdn/download | 默认三项已迁移；旧 CLI 的任意 URL 文件批处理与 `--merge` 不是新入口的同名参数，需要改成多来源/依赖配方 |
| `convert_file_yaml.py`、`convert_file_json.py` 与本地编译工作流 | 独立 convert 配置、配方 convert.json、两个适配器、--compile | 显式路径已迁移；按新配置增加文件，不再改旧脚本的 files 数组 |
| `convert_sukka_rules_to_yaml.py` 和两个 sync-compile 工作流 | --sukka-dir / 手动 upstream 选项 | 默认未开启；完整替换前必须开启上游导入并验收 |
| `auto/Anywhere/`、convert-anywhere-rules.yml | 本轮不处理 | 保留 |
| build-geoip.yml 的下载、MMDB/DAT、v2dat 与格式生成 | 本轮不处理 | 保留 |
| sync-workflows.yml | 本轮不处理 | 单独决定 main/rm 镜像安排 |

新版也不是所有原产物的字节等价替换：mihomo 混合规则改为 classical 主 YAML，domain/ipcidr 的 MRS 可能只是子集；sing-box 原生 JSON 保持结构，文本规则按支持字段转换；无法等价转换的类型会报告。客户端引用的 behavior、文件名、URL 和二进制是否涵盖全部规则，需要按照输出清单逐一确认。

如果仍有人直接订阅 `rules/*/original/*`，当前新版不会持续更新那些路径。必须先迁移订阅地址或补充原始副本输出功能，不能靠删除旧脚本完成替代。

已有 rules 文件不全是可再生输出：独立 convert 的输入、手写原生规则及其他流程文件仍是必要来源。不要删除整个 rules 目录来试图“让新脚本重建一切”。

## 6. 正式接管后才能清理旧脚本和工作流

以下是正式发布阶段需要完成的工作，**当前预览工作流尚未实现这些步骤**：

1. 确定发布分支、规则 URL 与需要保留的输出清单，处理第 5 节差异；保留可回退的旧版本。
2. 选择统一构建频率，增加 schedule，并调整 build job 只允许 workflow_dispatch 的条件。仅添加 cron 行不会让当前 build job 在定时事件执行。
3. 为非手动事件设置明确的 profile/compile/upstream 默认值；当前 inputs 只针对手动运行，不能假设 schedule 上仍有这些值。
4. 增加单一发布步骤：读取完整成功产物及清单，只更新归该流程管理的路径。保留必要的源规则、手写文件、Anywhere、GeoIP 等内容；禁止整目录盲目同步删除。
5. 为发布步骤配置所需写权限与分支策略，构建验证保持只读；发布前核对远端仍处于构建时的源提交，变化时重新构建，避免用旧输入产物覆盖新提交。
6. 停用已被新版接管的旧定时任务，等待旧运行结束，避免它们继续写同一批文件。新版的 concurrency 不会锁住使用其他 group 的旧工作流；Anywhere/GeoIP 等保留的发布者也需协调提交。
7. 验证一次完整生成、发布、客户端拉取和后续自动运行，并确认失败时不发布部分产物。
8. 确认无调用者后，再删除已替代的旧脚本和对应工作流。不要先删脚本而保留仍调用它的工作流，也不要把 GeoIP、Anywhere、镜像同步混入删除范围。

计划清理的工作流通常是已迁移的 `filter-*.yml`、`convert-ruleset.yml`、两个 `convert-local-list-*`，以及确认启用 upstream 后的两个 `sync-compile-*`。它们只有在以上接管完成后才属于删除候选；文件名模式不是删除命令。

所以，“GitHub 测试成功”是切换条件之一；还要完成发布与定时接管，才可以删除对应的旧实现。当前没有自动发布功能，也未在此阶段实际推送、停用或删除任何旧脚本/工作流。

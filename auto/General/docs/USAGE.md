# 按步骤使用单任务 YAML

命令均在仓库根目录执行。需要 Python 3.11+ 和 PyYAML；General 与 Anywhere 共用根目录的 [requirements.txt](../../../requirements.txt)，只需安装一次。CIDR 集合运算另需 Node.js（工作流使用 22）及独立 npm 依赖；MRS/SRS 才需要客户端编译器。旧实现及历史依赖表已从当前目录移除。

## 1. 安装并运行离线示例

```sh
python -m pip install -r requirements.txt
python auto/build.py --plan
python auto/build.py --config auto/General/examples/pipeline.yaml --offline
```

`--plan` 校验配置并显示顺序，不下载、不写产物。示例输出在 `.build/example/`，默认构建在 `.build/current/`。查看 `build-report.json` 中的任务、过滤统计、转换遗漏和文件摘要；`mihomo-providers.json` 说明各输出的实际 behavior。

直观统计入口是输出目录内的 `rules/catalog.md`，客户端明细在 `rules/mihomo/catalog.md` 和 `rules/sing-box/catalog.md`。表格展示名称、来源说明、规则数、主动剔除数、转换跳过数和产物链接，Anywhere 也使用相同列；计数边界见 [统计目录](CATALOGS.md)。

## 2. 复制一份 YAML 新增任务

在 PowerShell 中执行：

```powershell
Copy-Item -LiteralPath auto/General/examples/task-template.yaml -Destination auto/General/config/tasks/my-app.yaml
```

Linux/macOS 可用 `cp auto/General/examples/task-template.yaml auto/General/config/tasks/my-app.yaml`。完整模板在每个字段旁有中文注释，不需要再创建任何配套的 filter/remove/add/convert 文件。

按顺序修改：

1. `id`：全仓库唯一，例如 my-app；命令行 `--jobs` 使用它。文件名建议与 id 一致。
2. `sources`：每项只填 path、url、job 中的一项，其余留空。可列多个输入，按列出顺序合并；path 相对仓库根目录，job 引用另一个任务的 id。
3. `references`：需要参照文件时填写，与 sources 使用相同格式；无需参照则留空。
4. `filter/remove/add`：在同一份文件内填写需要的筛选、删除和追加操作。不用的字段保持空白。
5. `output`：需要保存处理后的 LIST/TXT 时填写带扩展名的路径；纯转换可留空。
6. `convert.outputs`：需要哪个客户端就填写哪个输出基础路径，不带扩展名；不用的客户端留空。

以下是可直接运行的精简例子；完整模板额外展示所有可选字段：

```yaml
id: my-app
enabled:
sources:
  - path: rules/ProxyUS.list
    url:
    job:
    format: rules
    allow_empty:
references:
output: rules/custom/MyApp.list
filter:
  exact_match: line
  preserve_source: true
  merge_covered: false
remove:
  types:
    - USER-AGENT
  coverage:
    - 'DOMAIN-SUFFIX,cn'
  rules:
  contains:
  markers:
add:
  rules:
  overrides_exclude:
convert:
  outputs:
    mihomo: rules/mihomo/custom/MyApp
    sing-box: rules/sing-box/custom/MyApp
  local:
  filter:
cidr:
regional:
```

纯转换同样使用上述结构：清空 `output`，按需清空 filter/remove/add，保留 sources 与 convert.outputs。只生成 LIST 时保留 output、清空 convert.outputs。一个客户端路径为空就不生成该客户端；两种输出均为空时只在内存处理，可供其他任务通过 job 引用。

### 空值、默认值和输入格式

任务可选段/字段允许省略、写 `null`、空字符串或只写 `key:`；`[]` 是空列表，`false` 是明确关闭。`id` 和至少一个有效 sources 输入不能留空；列表中不要放空的 `-` 占位。写错字段或填错类型仍报错，例如 `sort: "false"` 不是布尔值。

空段意味着采用默认行为：filter 留空仍精确去重；references 非空而 mode 留空时默认 exact 删除相同规则；默认不做覆盖合并。只有任务字段支持这种统一空值规则，pipeline 和全局辅助配置按参数表填写或省略。

普通 sources 支持 rules 文本、domainset、纯 CIDR 和 auto 探测，不直接读取完整的 mihomo provider YAML 或 sing-box 原生 JSON。原生文件使用主配置 manual/upstream 入口，保留逻辑结构。YAML 重构改变的是配置文件格式。

规则字符串建议加单引号，如 `'USER-AGENT,Prime%20Video*'`。单引号中的反斜杠按原样保留，不需要像 JSON 一样加倍；需要单引号本身时写两个单引号。数组每项用 `-` 分行，同一层字段不要重复定义。

### 常用操作选择

| 需求 | 在任务内填写 |
| --- | --- |
| 删除参照文件中的完全相同行 | references + filter.mode=exact + filter.exact_match=line |
| 提取被参照文件覆盖的源规则 | references + filter.mode=covered |
| 删除被参照文件覆盖的源规则 | references + filter.mode=uncovered |
| 按完整行删除指定规则 | remove.rules + filter.exact_match=line |
| 添加规则 | add.rules |
| 仅保留 com 域名后缀 | filter.mode=covered + filter.coverage 中写 DOMAIN-SUFFIX,com |
| 删除 cn 域名后缀 | remove.coverage 中写 DOMAIN-SUFFIX,cn |
| 删除当前任务全部 USER-AGENT | remove.types 中写 USER-AGENT |
| 删除上游作者标记规则 | remove.markers 中写规范化后的稳定片段，见下节 |
| 同时处理 IP 完整覆盖与其他类型等值匹配 | filter.coverage_scope=all |
| 需要真实 IP 差集/交集并拆分网段 | cidr.operation=difference/intersection，并填 references |

覆盖选择输出的是源规则；DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD 的具体边界见 [文件筛选示例](../examples/file-filtering/README.md)。`add.overrides_exclude` 默认 true，可恢复普通排除；始终不能恢复 remove.types 禁用的类型。

### 高效删除上游作者标记

在需要清理的任务中填写 `remove.markers`，无需同时在 `remove.rules` 中逐条枚举标记域名：

```yaml
remove:
  markers:
    - by5ukk4w
    - bysukk4w
    - bysukka
```

引擎将规则值和每个关键词转为小写，并去掉 `-`、`_`、`.`，只要规则值包含任意关键词就删除整条规则。因此 `by_5ukk4w`、`BY.5UKK4W`、`by-5ukk4w` 均由 `by5ukk4w` 命中；`by.sukk4w` 由 `bysukk4w` 命中；`by_sukka`、`by_sukkaw` 由 `bysukka` 命中。标记前面的句子和后面的域名变化时，只要上述作者片段仍在，就无需追加完整规则。

保留关键词中的 `by`，可避免直接使用 `sukka` 等作者名时误删 `sukka.dev`、`sukkaw.example` 这样的普通域名。这里是规范化后的子串匹配，不是正则或通配符，不要加 `*`；也不会自动把数字 `5` 换成字母 `s`。若正常业务域名本身包含这些完整片段，仍会被删除；若作者完全改名或去掉 `by`，则需要根据新样本调整名单。

任务中的名单只影响该任务。现有 10 个使用作者标记清理的任务均已采用上述三项；其他任务不会自动启用。文本任务按规则值匹配，适用于 DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD 等类型；手动 `add.rules` 默认在过滤后追加，若希望追加项也接受标记过滤，设置 `add.overrides_exclude: false`。

`pipeline.yaml` 的上游导入入口另有一份名单，mihomo 与 sing-box 用同文件 YAML 锚点共享：

```yaml
upstream:
  mihomo:
    directory: Clash
    pattern: '**/*.txt'
    filter:
      remove_markers: &builder_markers
        - by5ukk4w
        - bysukk4w
        - bysukka
    copy_original: true
  sing-box:
    directory: sing-box
    pattern: '**/*.json'
    remove_markers: *builder_markers
```

修改锚点下的三行即可同时调整两个上游入口；锚点只在同一 YAML 文件内有效，不会跨文件覆盖任务名单。sing-box 原生导入仅清理 `domain` / `domain_suffix` 中的匹配值，并保持原有逻辑条件；不对所有 JSON 字段做全文替换。

`copy_original` 和 `snapshots` 保存的原始快照、源文件注释及许可信息保持原样。修改名单后请用 full 构建验证（可加 `--jobs ai`），因为有 output 的 local 任务只转换已有快照，不会重跑这次筛选。

### 验证新配置

```sh
python auto/build.py --jobs my-app --plan
python auto/build.py --jobs my-app --offline --output auto/General/.build/my-app
```

上例只用仓库已有源文件，因此可离线执行。换成远程 URL 后，首次运行去掉 `--offline`；该选项只读取已缓存来源，不负责下载。任务依赖会自动加入，输入缺失或下载失败会明确报错。

主配置自动发现 config/tasks 下的 `.yaml/.yml`（含子目录）。只增加或修改一个文件即可；不需要改 pipeline、Python 或工作流。复制现有业务任务时还应清理它原来的增删名单、引用和输出路径，避免继承无关条件。

### full 与 local

| 模式 | 实际执行内容 | 用途 |
| --- | --- | --- |
| full（默认） | 重新取得输入，按依赖执行筛选、增删和转换 | 新任务和修改过滤条件都用它；可配 --jobs |
| local，任务有 output | 仅选 convert.local=true 的任务，读取仓库中已生成的 output，再转换；顶层筛选不重跑 | 检查已有规则的格式转换 |
| local，任务无 output | 对 convert.local=true 的任务直接处理 sources/references，再转换；不写中间文本 | 检查已有文本的纯转换或附加过滤 |

local 不运行完整任务依赖链，job 引用必须能读到被依赖任务已有的 output；缺失时用 full。新模板的 convert.local 默认 false。不要用 local 判断刚改的过滤条件是否生效，也不能将 local 产物正式发布。

## 3. 完整过滤、转换、编译

```sh
npm ci --prefix auto/General/rulekit/filter/cidr --ignore-scripts --no-audit --no-fund
python auto/General/tools/install_compilers.py --output auto/General/.build/bin --lock auto/General/.build/compiler-lock.json
```

安装器查询两个客户端的最新正式版本；拒绝 draft/prerelease，记录附件信息并校验提供的 SHA-256。不在配置中固定版本。Windows 可执行文件带 .exe，Linux 不带。

已有上游检出目录时，Windows 完整预览示例：

```powershell
python auto/build.py --compile --mihomo-bin auto/General/.build/bin/mihomo.exe --sing-box-bin auto/General/.build/bin/sing-box.exe --sukka-dir auto/General/.build/upstream --output auto/General/.build/preview
Copy-Item -LiteralPath auto/General/.build/compiler-lock.json -Destination auto/General/.build/preview/compiler-lock.json
```

`--sukka-dir` 指向实际 Sukka Git 检出目录，包含配置中的 Clash 和 sing-box 目录。CLI 不替你克隆仓库；GitHub workflow 会自动检出。未提供该参数的 full 可以调试过滤链，但不是完整正式发布包。

本地调试通常停在预览。完整发布必须包含两个目标、全部默认任务、上游、全部编译产物和编译器锁文件。

## 4. 在 GitHub 预览和正式运行

将代码和配置提交到开发分支后，源代码/配置相关 push 和 PR 运行 verify；不会从开发分支正式发布。纯说明变更运行 Rules documentation。

在 Actions → Rules v2 → Run workflow 选择开发分支，使用 `profile=full`、`compile=true`、`upstream=true`、`publish=false` 完整预览。检查 build 成功、报告没有意外转换遗漏，再查看 artifact 中的规则和统计目录。verify 绿色只代表离线检查成功。

合并到 main 后，匹配工作流路径的变更会自动构建并发布。需要手动正式发布时选择 main 或 rm，并设 `publish=true`。无实质变化时成功结束但不新增提交。

工作流输入、main/rm 同步、订阅兼容、发布失败处理和回退统一见 [运行维护](OPERATIONS.md)。新增普通任务使用现有工作流，无需再建立一套入口。

## 5. 命令行参数

| 参数 | 默认 | 含义 |
| --- | --- | --- |
| --config PATH | auto/General/config/pipeline.yaml | 主配置文件 |
| --root PATH | 由入口位置推导的仓库根 | 输入和缓存的根目录 |
| --output PATH | output_root | 隔离产物目录，允许绝对路径，但禁止覆盖仓库根、rules 和代码目录 |
| --profile full/local | full | 选择构建范围 |
| --jobs ID,ID | 全部 enabled 任务 | full 中选择任务，自动包含依赖；local 不允许此参数 |
| --target mihomo/sing-box | 配置 targets | 可重复指定，限制目标客户端 |
| --offline | false | 远程输入只读现有缓存，允许过期但不允许缺失/损坏 |
| --compile | false | 调用客户端编译器 |
| --mihomo-bin PATH | PATH 中的 mihomo | 指定可执行文件 |
| --sing-box-bin PATH | PATH 中的 sing-box | 指定可执行文件 |
| --sukka-dir PATH | 无 | 上游检出目录，只读 |
| --rebuild | false | 禁用本轮计算和编译缓存 |
| --plan | false | 仅校验并显示任务顺序 |
| --help | — | 显示帮助 |

## 6. 辅助工具参数

| 工具 | 参数 | 说明 |
| --- | --- | --- |
| install_compilers.py | --config | 默认 config/compilers.yaml |
| 同上 | --output | 安装目录；实际安装时必填 |
| 同上 | --resolve-only | 只解析版本，不下载 |
| 同上 | --lock | 写本轮版本及附件锁文件 |
| 同上 | --resolved | 读取已解析锁文件安装，不再次查询；不能与 --resolve-only 同用 |
| 同上 | --github-output | 追加 Actions cache_key 和版本输出 |
| publish_rules.py | --generated | 完整 bundle 目录，必填 |
| 同上 | --root | 发布 checkout，默认当前目录，必须干净 |
| 同上 | --expected-commit | 必填，完整源 Git SHA，与 bundle/checkout 一致 |
| 同上 | --branch | 仅 main，默认 main |
| 同上 | --apply | 默认 false 只验证预览；指定后提交并正常推送 |
| config_reference.py | --check | 校验参数文档和编辑器 schema；不带该参数则同时重新生成 |
| check_independence.py | 无 | 仅复制活动实现、配置及必要输入，在临时目录验证构建；无仓库修改 |
| examples/run.py | --no-cidr | 跳过 Node.js 场景，仍验证其余示例 |
| compare_outputs.py | --original / --generated | 原目录（默认仓库根）和新产物目录（必填）；比较各自 rules/ |
| 同上 | --report | 可选 JSON 差异报告路径 |
| 同上 | --strict | 检查缺失文件并逐字节比较；有差异返回失败。默认仅作宽松迁移参考，忽略 LIST 顺序/注释，不可据此证明语义完全相同 |
| build_summary.py | --report / --output | 两者必填，将报告统计追加到 Markdown 摘要 |

## 7. 故障定位和清理

配置错误先运行 --plan；新应用先 --jobs 单独调试。下载失败检查 URL 和 HTTP 错误；网络不可用时只有已具备所有缓存才能 --offline。编译失败检查内核路径和原生输入，不能发布未完成的产物。

同一输出目录用锁防止并发覆盖。异常终止留下的 .lock/.stage-*/.previous 需要确认没有构建进程后再检查和恢复；不要盲目删除目录。不同试验使用不同 --output。

### Zed 提示 Expected one of array, null

SchemaStore 会将 `**/tasks/*.yaml` 和 `**/tasks/*.yml` 自动识别为 Ansible 任务列表。这里的配置是 Rulekit 任务对象，因此套用 Ansible schema 会出现 `Incorrect type. Expected one of array, null.`；无需给文件最外层添加 `-`，也无需删除合法的空字段。

仓库 `.zed/settings.json` 已将普通任务、国家变体、示例及模板显式关联到 `auto/General/schemas/task.schema.json`。请用 Zed 打开仓库根目录；设置加载后如仍显示旧诊断，重新打开项目。新建到这些目录的 `.yaml/.yml` 会自动继承关联，无需逐份设置。

此 schema 从实际字段定义生成，提供中文提示、合法空值、必填字段和类型检查；不会关闭其他 YAML 的校验。它是编辑器元数据，不是另一份需要手工维护的业务配置。参数调整后运行 config_reference.py 即可同时更新文档和 schema。依赖关系、文件路径及组合条件仍以 `python auto/build.py --plan` 的结果为准。

回归命令：

```sh
python -m unittest discover -s auto/General/tests -v
python -m unittest discover -s auto/Anywhere/tests -v
node --test auto/General/rulekit/filter/cidr/operate.test.mjs
python auto/General/examples/run.py
python auto/General/tools/config_reference.py --check
python auto/General/tools/check_independence.py
```

缓存清理与日期变化的判断见 [架构说明](ARCHITECTURE.md#增量构建与无变化发布)；历史文件恢复、依赖维护和正式回退见 [运行维护](OPERATIONS.md)。

## 旧 JSON 配置字段对照

活动配置已经迁移为单任务 YAML，现有任务无需再迁移。本表仅用于从 Git 历史复用旧配置：将一个任务原来的 job/filter/remove/add/convert 合在 `config/tasks/<名称>.yaml`；国家变体任务放在 `config/regional/`。不要只改扩展名，也不要同时扫描新旧任务而造成 ID 或输出冲突。

| 旧位置 | 新任务 YAML 中的位置 |
| --- | --- |
| job.json：id / enabled / sources / references / output | 同名顶层字段 |
| job.json：kind=rules | 不必填写；默认普通规则处理 |
| job.json：kind=cidr、operation、split_ipv6 | `cidr.operation`、`cidr.split_ipv6` |
| filter.json：mode、exact_match、preserve_source、coverage、coverage_scope、suffixes、suffix_to_domain、sort、merge_covered | `filter` 下的同名字段 |
| filter.json：地区预设、threshold 与域名分类列表 | `regional` 下同名字段；不必再写 mode=regional |
| remove.json：types / rules / coverage / contains / markers | `remove` 下同名字段 |
| add.json：rules / overrides_exclude | `add` 下同名字段 |
| convert.json：outputs / local / filter | `convert` 下同名字段；日常过滤统一写顶层 filter/remove/add |
| 独立转换 JSON：source | 顶层 `sources` 的一个数组项 |
| 独立转换：filter.drop_types / remove / add | 顶层 `remove.types` / `remove.rules` / `add.rules` |
| job.targets 或主配置隐式推导的转换输出 | 显式填写 `convert.outputs`；留空不会自动转换 |
| 主配置 recipe_dirs + conversion_dirs | `task_dirs: [tasks, regional]` |
| policies / compatibility / unsupported / compilers 的 JSON 文件 | 对应同名 `.yaml` |

迁移时保留原任务的匹配方式。`exact_match` 默认 value；新模板显式设置 line 与 `preserve_source=true`，不会自动改变其他任务。空字段、追加优先级和 local 模式的边界见第 2 节；特别是 `remove.types` 只作用于所属任务，追加也不能恢复禁用类型。

旧 JSON 读取能力保留用于历史回归。恢复旧版本时应连同配套代码、主配置和目录一起恢复；无论使用哪种格式，构建和发布 checkout 的配置摘要都必须一致。

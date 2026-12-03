# 规则处理改写版

本实现按照本目录原 `README.md` 的要求新增。旧脚本、旧工作流、现有 `rules/`、`auto/Anywhere/` 和原 General 文件均保留，用于并排比较。统一入口是仓库根目录下的 `python auto/build.py`，要求 Python 3.11+。

新增规则、复制配置、GitHub 测试、正式发布前的差异与旧文件清理条件，见 [使用与迁移操作说明](MIGRATION.md)。当前工作流是只读预览，没有定时发布或自动更新仓库 rules/；完整构建测试通过后还需完成发布接管，才能移除对应旧实现。实际运行记录见 [VERIFICATION.md](VERIFICATION.md)。

## 目录与职责

```text
auto/build.py                         统一入口
auto/General/
  config/pipeline.json                配置发现入口、并发、缓存、目标应用
  config/policies.json                共用区域变体策略
  config/recipes/<任务 ID>/           49 个规则配方，默认启用 48 个
    job.json                         来源、参照、输出路径、依赖
    filter.json                      过滤模式、排序等策略（可选）
    remove.json                      本配方的删除规则与删除类型（可选）
    add.json                         自定义添加名单（可选）
    convert.json                     目标格式及文件名（可选）
  config/convert/                     无过滤任务的独立转换映射
  config/compilers.json               官方仓库与 latest-stable 更新通道
  examples/                          可直接运行、复制的独立配方
  rulekit/model.py                    统一规则模型和输入解析
  rulekit/sources.py                  下载、重试、缓存、原子写入
  rulekit/filter/                     与客户端无关的过滤
    cidr/                            fast-cidr-tools 的独立 Node.js 包
  rulekit/convert/                    通用 list 序列化和适配器加载
  rulekit/config.py                   校验与依赖排序
  rulekit/pipeline.py                 组合各阶段，不保存业务过滤名单
  tests/                             离线回归测试
  tools/                             最新正式版解析安装与只读产物比较
  .cache/                            HTTP 缓存（Git 忽略）
  .build/                            对比产物、下载工具（Git 忽略）
auto/mihomo/convert.py                YAML 行为选择和 MRS 命令
auto/sing-box/convert.py              JSON 字段映射和 SRS 命令
.github/workflows/rules-v2.yml        新构建流程，对比阶段仅上传产物
```

现有 `General/io.py` 包含空字节，直接导入会产生语法错误。入口将 General 路径加入模块搜索路径后导入新的 `rulekit`，不经过旧 `General/__init__.py`。原文件留作对比；新实现的运行不依赖旧脚本。

## 先运行本地转换

在仓库根目录执行；Windows 终端如使用 GBK，可把 `python` 换成 `python -X utf8`。

```sh
# 校验配置、显示依赖顺序，无网络请求或产物写入
python auto/build.py --plan

# 使用现有规则，仅生成 YAML/JSON；不需要 Node.js 或第三方 Python 包
python auto/build.py --profile local --offline

# 使用已经选定的本地内核编译；跟随正式版的安装步骤见下文
python auto/build.py --profile local --offline --compile

# 仅生成一个应用
python auto/build.py --profile local --target sing-box
```

默认结果位于 `auto/General/.build/current/`，内部保留 `rules/...` 层级。输出目录包含：

- `build-report.json`：任务顺序、规则统计、输入内容 SHA-256、产物 SHA-256、无法转换的完整规则列表、编译结果。
- `mihomo-providers.json`：每个 YAML 的 `behavior`、对应二进制路径、是否仅覆盖主文件的一个子集。
- `.rulekit-output`：专用输出目录标记，防止误覆盖非构建目录。

每次成功构建替换本次指定的独立输出目录。网络、解析、过滤或编译失败时，保留上一轮完整产物；同一输出目录的并行运行会被锁拒绝。`--jobs` 只构建选择项及其依赖，因此建议用不同 `--output` 保存不同对比范围。进程被强行终止时可能留下 `.lock`、`.stage-*` 或 `.previous`，确认没有构建进程后再人工检查、恢复，不自动删除不明目录。

## 重建完整过滤链

```sh
# 只给 IP 运算组件安装依赖，根 package.json/package-lock.json 不变
npm ci --prefix auto/General/rulekit/filter/cidr --ignore-scripts --no-audit --no-fund

# 所有默认过滤任务 + 转换（48 个任务）
python auto/build.py --output auto/General/.build/full

# 加上实际二进制编译
python auto/build.py --compile --output auto/General/.build/full

# 小范围调试；自动先生成 Google 等 Global 的依赖
python auto/build.py --jobs global --output auto/General/.build/global

# 使用已下载缓存复现，禁止联网
python auto/build.py --offline --compile --output auto/General/.build/replay

# 黑名单后缀版本独立输出，不与默认白名单版本争写 reject.list
python auto/build.py --jobs reject-black --output auto/General/.build/reject-black
```

源 URL 仅从配置读取；本地路径以仓库根目录为基准，与启动时的工作目录无关。旧脚本读取本仓库 GitHub 地址的地方已改为本地路径；该路径若由另一个任务生成，就自动成为本轮依赖，绝不回退到上一轮文件。任一必要输入读取失败都会终止构建，避免把下载失败当作空规则发布。

远程输入按 URL 去重、并发下载，一次构建共享内容和解析结果；跨运行以 SHA-256 命名缓存，默认有效期 6 小时。`network.cache_ttl_seconds: 0` 表示联网模式始终刷新；`--offline` 明确允许使用过期缓存。不会在联网失败后偷偷使用过期内容。HTTP 4xx（408/429 除外）立即失败，暂时性失败使用有限重试。

## 改配置和复用

`pipeline.json` 的 `recipe_dirs: ["recipes"]` 递归扫描每个目录的 `job.json`，`conversion_dirs: ["convert"]` 扫描独立转换 JSON。新增应用规则时，只需新建目录并放入配方，**不需要编辑主配置、Python 或工作流**。迁移配方的 `legacy` 字段指出对应旧脚本。

只有 `job.json` 必填，其余文件按需创建。`examples/new-app/` 提供完整模板，可复制到 `config/recipes/`；先运行独立示例，无须加入默认构建：

```sh
python auto/build.py --config auto/General/examples/pipeline.json --offline
```

示例应留下 `keep.example`、`service.example` 和 `manual.example` 三条域名规则。接入自己的规则时，修改新目录里的 ID、来源和输出名。

| 文件 | 职责 | 常用字段 |
| --- | --- | --- |
| `job.json` | 输入、参照、输出与任务属性 | `id`、`sources`、`references`、`output`、`enabled` |
| `filter.json` | 过滤算法与策略 | `mode`、`preset`、`suffixes`、`suffix_to_domain`、`sort` |
| `remove.json` | 本配方的删除条件 | `types` 整类删除、`rules` 精确规则、`contains` 子串、`markers` 上游标记 |
| `add.json` | 添加名单与优先级 | `rules`、`overrides_exclude`（默认 true） |
| `convert.json` | 目标格式与输出名 | `outputs`、`local`（配方内默认 false）、可选 `filter` |

例如 `job.json`：

```json
{
  "id": "example",
  "sources": [{"path": "rules/MyInput.list", "format": "rules"}],
  "references": [{"job": "google"}],
  "output": "rules/lite/Example.list"
}
```

`convert.json` 自动使用同目录任务的输出，输出填写不带扩展名的路径：

```json
{
  "outputs": {
    "mihomo": "rules/mihomo/lite/Example",
    "sing-box": "rules/sing-box/lite/Example"
  },
  "local": false
}
```

`local: false` 在 `--profile local` 时跳过该转换，适合尚无旧产物的新配方；full 模式使用本轮生成结果。已有仓库文件需要参与 local 转换时设置 true，迁移配方已显式保留这一行为。禁用任务的配套转换在默认 full 构建中跳过；显式 `--jobs` 可选择该任务。没有 `convert.json` 时，full 模式按目标列表自动转换到 `rules/<应用>/<任务相对路径>`；`job.json.targets` 可限制这个自动转换范围。

只转换现有文本文件时，在 `config/convert/` 新增一个 JSON，包含 `source` 和 `outputs`，可选 `filter`；无须创建过滤任务。独立转换默认参与 local 构建。旧版 `job_files` 和内联配置仍可读取，但默认配置已拆分；同一策略字段在内联和独立文件中重复定义会报错，避免覆盖规则不清楚。

输入用 `url`、`path` 或 `job` 三选一；`format` 支持 `rules`（TYPE,value）、`domainset`（`.example.com`/`+.example.com`）、`cidr`、`auto`（上游混合文本）。允许空源时显式填写 `allow_empty: true`，默认拒绝空文件。输入路径以仓库根目录为准；配方及转换的输出路径均相对本轮隔离构建目录。重复任务 ID、输出冲突、缺失配置目录会明确报错。

| 过滤模式 | 作用 |
| --- | --- |
| `exact` | 按类型和值排除、可选子串删除、追加规则 |
| `covered` | 保留被 references/coverage 中域名、后缀、关键词覆盖的规则 |
| `uncovered` | 保留未被覆盖的规则 |
| `suffix_allow` / `suffix_deny` | 按完整域名标签边界允许/排除后缀 |
| `regional` | 达到区域变体阈值后移除对应品牌的区域域名 |

`suffix_to_domain` 保留 YouTube 特定 API 的后缀转精确匹配；non_ip 配方在各自 `remove.json.types` 中列出 IP 类型；`preset` 引用公共策略，避免复制整份地区列表。区域变体策略仍然是原启发式，不宣称等价于 Public Suffix List；原脚本注释与配置不同的 `.co` 等策略不擅自修改。

CDN/RejectDesktop 使用 `covered`；AWAvenue 广告补充使用 `uncovered`，两者方向不同。域名覆盖使用反向后缀树，防止 `badexample.com` 被 `example.com` 错误覆盖。按类型/值过滤使用集合，按原始顺序输出，避免列表查找随规则数量平方增长。

新增网站、服务或应用的规则只需上面的配方。新增一种当前没有实现的客户端格式时，仍需要在 `auto/<客户端>/convert.py` 实现 `convert(rules)` 与 `compile_command(...)`，并注册适配器。过滤器只接触统一 Rule 对象，不需要重新实现网络或排除逻辑。

## 在 remove.json 中按类型删除

在**对应配方**的 `remove.json` 中填写 `types`，即可删除该配方中指定类型的所有规则。例如 Amazon 不需要任何 USER-AGENT 规则时，只需：

```json
{
  "types": ["USER-AGENT"]
}
```

这会删除 `USER-AGENT,InstantVideo.US*`、`USER-AGENT,Prime%20Video*`，以及今后上游新增的其他 USER-AGENT 规则，无须逐条维护。`config/recipes/amazon/remove.json` 已按此方式调整，原来的域名、进程名和子串删除条件仍保留。

`types` 可以与原有删除条件一起使用，命中任意一种删除条件即可删除：

```json
{
  "types": ["USER-AGENT", "URL-REGEX"],
  "rules": ["DOMAIN,obsolete.example", "PROCESS-NAME,com.amazon.avod.thirdpartyclient"],
  "contains": ["tracking.example"]
}
```

该配置只作用于所在配方，不会给其他配方或仓库中的所有规则文件套用删除条件，也不修改源文件。该配方的 YAML/JSON 转换使用过滤后的结果；明确引用该配方输出的下游任务，也会读到过滤后的内容。不存在全局类型删除配置或命令行开关。

支持 DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD、DOMAIN-WILDCARD、IP-CIDR、IP-CIDR6、IP-ASN、GEOIP、USER-AGENT、URL-REGEX、PROCESS-NAME 等任意合法类型，包括未来新增的类型。类型名不区分大小写，HOST、IP6-CIDR 等别名会归一化。`"types": ["*"]` 删除该配方的全部类型；省略 `types` 或设为 `[]` 则保留原有逐条删除行为。

类型删除同时约束该配方的类型改写和 `add.json` 新增规则，不能被 `overrides_exclude: true` 绕过。普通删除仍按原有优先级处理。CIDR 配方在集合运算后应用同一套删除条件；报告中的 `type_removed` 和 `add_type_removed` 分别记录来源规则与新增规则的删除数量。`AND/OR/NOT` 仅匹配顶层类型，不拆改其嵌套条件；原生 YAML/JSON 复制路径保持原样。

修改配方后用 full 模式运行，例如 `python auto/build.py --jobs amazon --output auto/General/.build/amazon`。`--profile local` 只转换现有文件，不执行配方的增删过滤。

## 跟随最新正式版的编译器

`config/compilers.json` 仅保存官方仓库及 `channel: "latest-stable"`，不填写版本号。安装器每轮查询两个仓库的 `/releases/latest`，检查非 draft、非 prerelease 及正式版本标签，排除 alpha/beta/rc。查询失败会终止，不静默回退到旧缓存。支持 Windows/Linux amd64。

```sh
# 每次需要跟随正式版时运行；输出本轮版本快照及安装记录
python auto/General/tools/install_compilers.py --output auto/General/.build/bin --lock auto/General/.build/compiler-lock.json
```

Windows PowerShell 使用明确路径编译，避免 PATH 中存在其他版本：

```powershell
python auto/build.py --compile --mihomo-bin auto/General/.build/bin/mihomo.exe --sing-box-bin auto/General/.build/bin/sing-box.exe --output auto/General/.build/latest
```

Linux 使用同样路径并去掉 `.exe`。`auto/build.py --compile` 本身只运行指定路径或 PATH 的内核，不隐式联网更新；`--offline` 也不会触发下载。需要更新时先执行安装命令；需要离线重放时保留已安装的内核与版本清单。

CI 先 `--resolve-only --lock ...` 解析一次，再按解析版本/附件摘要恢复缓存，最后 `--resolved ... --output ...` 安装或校验。命中缓存也会核验二进制 SHA-256；版本或附件变化会更新缓存键，解析时间变化不会造成重复下载。下载文件在上游提供 SHA-256 时进行校验；全部下载成功后才替换内核。`compiler-lock.json` 随 CI 构建产物上传，`build-report.json` 记录内核实际返回的版本，便于追溯同一轮结果。

## 客户端格式与兼容性变化

### mihomo

- 纯域名输出 `behavior: domain`，纯 CIDR 输出 `behavior: ipcidr`。
- 混合规则、关键词、进程规则以及带 `no-resolve` 的 CIDR 使用 `classical` 主 YAML；避免旧实现把域名/IP 混在同一个纯值 payload 中。
- MRS 只对 domain/ipcidr 编译。混合文件另外生成 `.domain.yaml/.mrs` 与 `.ipcidr.yaml/.mrs`；这些文件是子集，**不能单独替代完整 classical 文件**。主文件以及子集在 manifest 中标明。
- 原先被丢弃的关键词等 mihomo 支持规则会进入 classical。使用新 YAML 前必须按 manifest 调整客户端 rule-provider 的 `behavior`。

### sing-box

- 每类字段独立成规则对象，保留列表各行之间的 OR 关系，防止进程/端口等条件与域名发生意外 AND。
- 生成 version 2 JSON；保留域名、CIDR、支持的进程字段、网络和端口/端口范围。
- 不转换不等价的类型；完整清单进入报告。`unsupported: "report"` 是默认行为，改为 `"error"` 可要求遇到不能转换的规则立即失败。
- `no-resolve` 保留于通用列表与 mihomo classical，但 sing-box headless rule 没有该逐条字段，JSON 只表达 IP 成员关系。正则和进程路径保持大小写，正则内的逗号不会被截断。
- 空结果使用 `rules: []`，不会生成匹配所有流量的 `{}`，且跳过空集合二进制编译。

### IP 集合组件

继续使用原作者的 `fast-cidr-tools`，在 `rulekit/filter/cidr/` 独立维护 package 与锁文件，固定 `0.3.4`。Python 统一下载并规范化 Surge `IP-CIDR,...,no-resolve`，Node.js 只接受 CIDR 数组和运算类型。

CloudIP 使用差集；RejectIP 使用真正的交集 `A - (A - B)`，替代原脚本对 `contains` 的误用。IPv4/IPv6 独立运算，再归并。默认始终写出两族文件，包括空 IPv6 文件，避免上次非空产物残留；`split_ipv6: false` 可输出合并的纯 CIDR 文件。RejectIP 文件名改为无空格的 `sukka_reject_ip_contain_china.txt`，方便工作流使用。

## Sukka 同步与手写规则

上游仓库只需检出一次，然后传给统一入口：

```sh
git clone --depth 1 --branch master https://github.com/SukkaLab/ruleset.skk.moe.git auto/General/.build/upstream
python auto/build.py --profile local --sukka-dir auto/General/.build/upstream --compile --output auto/General/.build/upstream-output
```

`pipeline.json.upstream` 指定两个应用的目录与 glob：mihomo 从 Clash 文本生成 YAML/MRS；sing-box 保留上游原生 JSON 逻辑结构并编译。目录为空或布局改变时明确失败，由配置调整路径。默认工作流可选开启这一步。

`manual` 配置仅复制匹配文件到隔离输出并编译，不修改源文件。mihomo 手写 YAML 必须显式配置其 `behavior`，不尝试“先 domain 失败再 ipcidr”猜测格式。当前配置的 mihomo manual 行为为 domain；若新增其他行为，拆分 glob 并分别配置。

## 新工作流与迁移

`Rules v2 (preview)` 在 push/PR 时运行离线测试和现有规则转换；手动运行时选择 full/local、是否编译、是否导入上游。构建链在同一 job 内顺序执行，输入并发下载、二进制并发编译；同分支重复预览可取消。内核安装到 `.build/bin`，每次启用编译的构建跟随官方最新正式版，并保存本轮版本清单。仓库中的 version 4 手写 sing-box JSON 保留原生结构，公共转换器生成的 JSON 仍保持 version 2。

此阶段只有 `contents: read`，成功后上传完整 artifact，没有 git commit/push。这样可以与旧任务同时验证，也符合先新建、再对比的要求。原工作流仍运行时，它们相互之间原有的提交竞争不会被新工作流自动消除。

正式切换顺序：

1. 比较新旧规则，确认报告中的不支持项、mihomo behavior 与 MRS 子集的使用方式。
2. 停用旧 filter、convert、Sukka sync 的定时任务，再给统一工作流配置所需 schedule。
3. 如仍需提交回仓库，只在所有阶段成功后增加一个发布 job，使用统一 concurrency group。并行构建分支只上传 artifact，不分别推送；提交前验证源分支没有变化，变化后重新构建，不盲目 rebase 旧产物。
4. 最后再替换旧脚本与输出路径。

`auto/Anywhere/`、GeoIP 的 MMDB/DAT 下载与 v2dat 提取、工作流镜像同步属于独立流程，本轮保持原样。新的公共 cidr 解析及客户端转换函数可供之后的 GeoIP 重构调用。

## 检查与对比

```sh
python -m unittest discover -s auto/General/tests -v
node --test auto/General/rulekit/filter/cidr/operate.test.mjs
python auto/General/tools/compare_outputs.py --generated auto/General/.build/current --report auto/General/.build/comparison.json
```

比较器只查看本次新产物对应的旧文件；列表忽略注释和顺序，JSON 忽略缩进，YAML/二进制比较字节。不把未纳入本次构建的旧文件视为应删除文件。新版不写生成时间到规则头，因此相同输入的重复构建不会造成时间戳 diff。远程源可能已更新，新旧仓库快照的差异不能全部归因为重构；报告中的输入哈希便于核对。

旧黑名单脚本的相邻字符串 `"ax" "co.uk"` 被 Python 拼成 `axco.uk`；新配置已拆成 `ax`、`co.uk`，并把黑名单作为独立可选任务。其余手工增删名单从旧脚本迁移，删除了名单内部的重复配置项。

规则来源保留于配置、生成列表 Source 注释和构建报告，感谢 SukkaLab、blackmatrix7、MetaCubeX、TG-Twilight、metowolf 等原作者。格式语义参考 mihomo 官方规则提供者文档、sing-box 官方 headless-rule 文档；集合算法依赖 fast-cidr-tools，锁文件保留其 MIT 许可信息。

# 按步骤使用

命令均在仓库根目录执行。需要 Python 3.11+；只有 CIDR 运算需要 Node.js（工作流使用 22）及其独立依赖；MRS/SRS 才需要对应客户端编译器。规则构建本身使用 Python 标准库；根 requirements.txt 供 Anywhere 使用。

## 1. 校验与小范围试运行

```sh
python auto/build.py --plan
python auto/build.py --config auto/General/examples/pipeline.json --offline
python auto/build.py --profile local --offline
```

`--plan` 不下载、不写文件，列出任务顺序。示例运行写 `.build/example`；默认运行写 `.build/current`。打开输出目录中的 `build-report.json` 查看任务、遗漏和文件清单，打开 `mihomo-providers.json` 查看 provider 的实际 behavior。

local 只转换仓库中已有的输入，不执行配方过滤。新增配方的 convert.local 默认 false，因此不能用 local 判断新配方是否成功；新配方应使用 full 和 --jobs。

## 2. 新增一个应用

PowerShell 示例：

```powershell
Copy-Item -LiteralPath auto/General/examples/new-app -Destination auto/General/config/recipes/my-app -Recurse
```

然后依次修改：

1. job.json：设置唯一 id（如 my-app）、sources 的 URL 或仓库内路径、output（如 rules/lite/MyApp.list）。参照其他任务时使用 source.job，或填写被该任务生成的 path。
2. remove.json：不需要某种规则时写 types，例如 `{"types":["USER-AGENT"]}`；需要精确删除才填 rules。不影响其他配方。

   后缀覆盖删除使用 `{"coverage":["DOMAIN-SUFFIX,cn"]}`，不需要 `contains:[".cn"]`。这样不会误删 cnbeta 等包含类似文字但不是 cn 后缀的域名。
3. add.json：写额外规则；overrides_exclude 决定普通排除与追加的优先级。禁止类型不能通过追加恢复。
4. filter.json：按需设置覆盖、后缀、区域策略或排序。无需过滤时可不创建此文件。
5. convert.json：填写目标客户端输出基础路径，如 rules/mihomo/lite/MyApp、rules/sing-box/lite/MyApp，不带扩展名。

若要求完全相同的原行才删除，设置 `exact_match: "line"`；希望结果保留源行的大小写和全部字段，再设置 `preserve_source: true`。多文件精确剔除、覆盖提取、指定规则删除的完整模板见 [file-filtering](../examples/file-filtering/README.md)。不需要客户端转换时可在 job 中设 `targets: []`，同时不创建 convert.json。

精确去重始终执行，覆盖合并默认关闭。需要移除被现有后缀或网段完整覆盖的项时，在 filter.json 写 `"merge_covered": true`；不会自动创建更宽的后缀，也不把关键词规则替代成其他类型。

```sh
python auto/build.py --jobs my-app --plan
python auto/build.py --jobs my-app --output auto/General/.build/my-app
```

检查结果与报告后再加入完整预览。配置会自动发现，不需要修改主配置、Python 或工作流。只有需要现有公共方法没有的新算法时，才新增公共实现和回归示例。

只转换已有文件时，复制 `config/convert/ProxyUS.json`，改 source.path 和 outputs。独立转换的可选 filter 使用内联字段（drop_types、remove、add 等）；与配方五文件入口的对应关系见 examples。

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

在 Actions 选择 Rules v2，Run workflow 输入如下：

| 输入 | 默认 | 含义 |
| --- | --- | --- |
| profile | full | full 执行过滤依赖链；local 仅转换已有文件 |
| compile | true | 生成 MRS/SRS |
| upstream | true | 检出并导入 Sukka 上游 |
| publish | false | false 只生成预览 artifact；true 才尝试发布 |
| rebuild | false | true 本轮不读写计算/编译缓存；不改变下载策略 |

先使用 full + compile + upstream + publish=false，查看 build/publish 校验和 artifact。verify 绿色只代表验证步骤成功；完整预览还要检查 build 成功、报告没有意外转换遗漏。

合并后的 main 相关源变更和定时任务会按现有正式策略发布；手动 publish=true 仅允许 main（默认分支 rm 的入口会明确检出 main）。发布任务独立取得写权限，与 GeoIP/Anywhere 共用发布并发组。

无实质变化时 publish 成功结束但不会产生新的 Git commit。这是正常结果；Actions artifact 中仍有本轮报告。当前默认分支 rm 需要保留对应工作流入口；入口同步由仓库现有同步流程维护。

长期仅保留 main 和 rm 两个分支：main 存放源码、配置、文档和发布产物；rm 保持默认分支，只同步 `.github/workflows/`，保留其自身 README，不合并 main 的其他文件。修改工作流后，Sync workflows 自动串行同步；也可手动运行该工作流补同步。rm 上的文档检查同样检出 main，因此不需要复制检查脚本。

迁移分支、备份分支只有在其提交已经包含于 main 或 rm、完整发布和工作流同步成功后才清理。回溯使用提交 ID：重构前正式实现为 `fdd6086864b59143825b4d5d712d3c57a5099079`，旧流水线切换前 main 为 `ba2442b381a5a090f2fcfd13e78f79265e5260e4`，rm 为 `d051920db1679b77cb6c40c7e3e6cab23469ceef`。这些提交仍保留于分支历史，不依赖备份分支名。

如果仓库的分支保护设置了必需检查，请在采用文档路径分流后核对要求的检查名：纯文档变更不会启动 Rules v2，不能要求它对每次文档提交都返回结果。

## 5. 命令行参数

| 参数 | 默认 | 含义 |
| --- | --- | --- |
| --config PATH | auto/General/config/pipeline.json | 主配置文件 |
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
| install_compilers.py | --config | 默认 config/compilers.json |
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
| config_reference.py | --check | 校验参数文档；不带该参数则重新生成 |
| check_independence.py | 无 | 临时副本中校验不依赖归档；无仓库修改 |
| examples/run.py | --no-cidr | 跳过 Node.js 场景，仍验证其余示例 |
| compare_outputs.py | --original / --generated | 原目录（默认仓库根）和新产物目录（必填）；比较各自 rules/ |
| 同上 | --report | 可选 JSON 差异报告路径 |
| 同上 | --strict | 检查缺失文件并逐字节比较；有差异返回失败。默认仅作宽松迁移参考，忽略 LIST 顺序/注释，不可据此证明语义完全相同 |
| build_summary.py | --report / --output | 两者必填，将报告统计追加到 Markdown 摘要 |

## 7. 故障定位和清理

配置错误先运行 --plan；新应用先 --jobs 单独调试。下载失败检查 URL 和 HTTP 错误；网络不可用时只有已具备所有缓存才能 --offline。编译失败检查内核路径和原生输入，不能发布未完成的产物。

同一输出目录用锁防止并发覆盖。异常终止留下的 .lock/.stage-*/.previous 需要确认没有构建进程后再检查和恢复；不要盲目删除目录。不同试验使用不同 --output。

回归命令：

```sh
python -m unittest discover -s auto/General/tests -v
node --test auto/General/rulekit/filter/cidr/operate.test.mjs
python auto/General/examples/run.py
python auto/General/tools/config_reference.py --check
python auto/General/tools/check_independence.py
```

历史目录删除见 LEGACY.md；正式环境原有切换与回退记录见 ../PRODUCTION.md。首次启用本次改进建议保存完整预览报告并比较订阅文件，再让后续自动更新接管。

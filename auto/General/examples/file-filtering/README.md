# README 新增的文件筛选与增删用法

```sh
python auto/build.py --config auto/General/examples/file-filtering/pipeline.yaml --offline
```

本例只输出 LIST：每个任务的 convert.outputs 留空。7 份单文件 YAML 放在 tasks 下，各自同时包含来源、参照、过滤、增删和输出；输入/参照文件均在本例目录中。

| 需求 | YAML 任务（tasks/ 下同名 .yaml） | 配置与结果 |
| --- | --- | --- |
| 从源文件删除一个或多个文件中的完全相同规则 | remove-files | references 列出多个文件；mode=exact，exact_match=line。17 条源规则删去 5 条，留下 12 条 |
| 从源文件提取被参照文件覆盖的规则 | extract-covered | mode=covered，coverage_scope=all；留下 app.example.com、example.com 后缀、192.0.2.0/24、2001:db8:1::/48 和 VideoApp，共 5 条 |
| 删除明确给出的完整规则，支持任意合法类型 | remove-rules | remove.rules 写完整行；exact_match=line。精确删除 10 条，留下 7 条 |
| 添加明确给出的规则 | add-rules | add.rules 添加 4 条不同类型的规则，共 21 条；任何合法类型都可添加 |
| 只保留指定规则覆盖的源内容 | keep-covered-rules | coverage 写 DOMAIN-SUFFIX,com，mode=covered；保留 3 条 com 域名规则 |
| 删除指定规则覆盖的源内容 | remove-covered-rules | remove.coverage 写 DOMAIN-SUFFIX,com；与普通精确删除并用，剩余 14 条 |
| 删除效率不合需求的整类规则 | remove-types | remove.types 指定类型；本例删除通配符、USER-AGENT、URL-REGEX，共删除 3 条，剩余 14 条 |

所有例子均设置 preserve_source=true：输出选中的源行，保留源行的大小写、字段和顺序，不把参照规则复制到结果。空白行和注释不属于规则，生成文件有稳定的来源说明。重复的相同有效行只保留首条。

## 完全一致的边界

exact_match=line 按完整有效文本比较：`DOMAIN,policy.example,ProxyA` 不会删除 ProxyB；没有 no-resolve 的 IP 行不会删除带 no-resolve 的行；大小写、逗号两侧空格、策略尾字段不同均不视为完全一致。首尾空白、BOM 与注释在解析时忽略。

迁移的既有任务默认 exact_match=value，沿用规范化后的类型和值比较，保证旧产物不变。需要上述严格用法时复制本例 YAML 中的 filter 段，不必改变其他任务。

## 本地与远程参照混用

sources/references 都使用相同 source 对象。将任意一项替换为下面形式即可：

```yaml
references:
  - url: https://你的规则服务器.example/remove.list
    format: rules
  - path: auto/General/examples/file-filtering/remove-a.list
    format: rules
```

这里的 URL 是占位示意，必须替换为实际可访问的规则文件。可以在同一个 references 数组混用多个 path 与 url，去除结果是所有参照规则的并集。首次下载不要带 --offline；之后已有缓存才可离线重现。

源文件也可以有多个：按照 sources 的顺序合并。各路径相对仓库根目录，不能填本机任意外部路径。

## 覆盖的边界

域名遵循标签边界：example.com 后缀覆盖 app.example.com，但不覆盖 badexample.com；精确域名不覆盖整个后缀规则。IP 要被单个参照网段完整覆盖，部分交叠不会把源网段截断，CIDR 选项也必须一致；需要交集截断时使用 cidr.operation=intersection。

其他规则类型仅在类型、值与有效选项相等时算覆盖。两个正则或通配符表达式的包含关系不会自动推断。covered/uncovered 决定保留或排除覆盖项，均以源规则为输出。

DOMAIN-KEYWORD 可覆盖包含该关键词的 DOMAIN 或 DOMAIN-SUFFIX；源规则也是 DOMAIN-KEYWORD 时，目前只判断关键词相等，不判断两个不同关键词的包含关系。DOMAIN-SUFFIX 不把文本包含后缀的关键词规则当成整个匹配范围都属于该后缀。通配符匹配具体域名、多个参照 CIDR 联合完整覆盖也不在当前覆盖筛选范围内。

`python auto/General/examples/run.py --no-cidr` 会检查本例的精确输出，而非只检查命令是否退出成功。

## 用规则表达后缀策略

第 5 条“仅保留 com 后缀”可以统一写成：

```yaml
filter:
  mode: covered
  coverage:
    - 'DOMAIN-SUFFIX,com'
  coverage_scope: all
  preserve_source: true
```

改成 uncovered 即删除匹配内容。也可把多条 DOMAIN-SUFFIX 写在参照文件，使用 references 引用。现有 suffix_allow/suffix_deny 继续兼容，新的配置优先使用 coverage 表达；suffix_allow 会直接检查任何规则的 value，而 DOMAIN-SUFFIX 覆盖只对域名语义规则生效，更能避免把进程名等当成域名。

如果还要保留 references 的精确删除模式，可直接把覆盖删除写在同一任务的 remove 段：

```yaml
remove:
  coverage:
    - 'DOMAIN-SUFFIX,cn'
```

它只匹配 cn 域名后缀，不误删 a.cnbeta.com、cn.example.com 或 PROCESS-NAME,client.cn。正式的 Google、Amazon、Cloudflare 已改用该方式；Google 的 `-cn.` 包含条件仍单独保留，因为它表达的是标签内容，不等价于 cn 后缀。reject-white/reject-black 的后缀配置已改成 coverage 规则列表。

区域变体阈值算法仍单独保留：它要判断同名域名是否出现足够多个地区变体，无法直接替换成“删除全部 cn 后缀”。

“删除某个后缀的规则”和“删除全部某类型规则”使用不同入口：前者使用 coverage，后者使用 remove.types。只填 USER-AGENT 类型名时，不需要也不应该伪造一个空值规则。

## 最后去重

默认在输入合并后和追加/改写后各去重一次，按类型、值、有效选项去重并保留首条及顺序；no-resolve 不同不合并。严格 line 模式按有效源行去重，策略字段或大小写不同的源行不合并。默认不删除被其他规则覆盖的“冗余”项。

确需合并时，在任务中设置 `filter.merge_covered: true`，默认值为 false。它移除已被现有 DOMAIN-SUFFIX 或更大 CIDR 完整覆盖的项，不把大量 DOMAIN 自动提升成更宽后缀，不处理关键词/正则的包含关系，也不跨不同选项或策略字段合并。报告中的 merged 显示合并数量。该选项与精确去重分开，符合第 8 条默认保留规则类型、不做大规模合并的要求。

# 历史实现归档与删除边界

旧工作流位于 `.github/legacy-workflows/`；Python 与 Node.js 实现分别位于 `auto/legacy-python/`、`auto/legacy-node/`。旧 JSON 配置与示例位于 `auto/legacy-config/json-v2/`，映射见 [归档说明](../../legacy-config/README.md)。归档保留历史内容，不是活动逻辑的包装器。

所有历史文件内容与原 Git 版本核对。映射中的 SHA-256 对文本统一 CRLF 为 LF 后计算，含 NUL 的二进制原样计算，避免 Windows/Linux 检出换行差异误报。`legacy-map.json` 是文档数据，不会被运行配置加载；移除归档后仍可保留映射作为历史记录。根 requirements.txt 另保留当前 Anywhere 依赖，旧版本完整收在 legacy-python。

## 对应关系

| 原位置 | 归档位置 | 当前替代入口 |
| --- | --- | --- |
| `auto/filter_adavenue.py` | `auto/legacy-python/filter_adavenue.py` | adavenue |
| `auto/filter_ai.py` | `auto/legacy-python/filter_ai.py` | ai |
| `auto/filter_amazon.py` | `auto/legacy-python/filter_amazon.py` | amazon |
| `auto/filter_cdn.py` | `auto/legacy-python/filter_cdn.py` | cdn |
| `auto/filter_cloudflare.py` | `auto/legacy-python/filter_cloudflare.py` | cloudflare |
| `auto/filter_connectivity_check.py` | `auto/legacy-python/filter_connectivity_check.py` | connectivity-check |
| `auto/filter_countries.py` | `auto/legacy-python/filter_countries.py` | regional-* 配方；filter/regional.py |
| `auto/filter_discord.py` | `auto/legacy-python/filter_discord.py` | discord |
| `auto/filter_domestic.py` | `auto/legacy-python/filter_domestic.py` | domestic |
| `auto/filter_facebook.py` | `auto/legacy-python/filter_facebook.py` | facebook |
| `auto/filter_github.py` | `auto/legacy-python/filter_github.py` | github |
| `auto/filter_global.py` | `auto/legacy-python/filter_global.py` | global |
| `auto/filter_google.py` | `auto/legacy-python/filter_google.py` | google |
| `auto/filter_lan.py` | `auto/legacy-python/filter_lan.py` | lan |
| `auto/filter_microsoft.py` | `auto/legacy-python/filter_microsoft.py` | microsoft |
| `auto/filter_reddit.py` | `auto/legacy-python/filter_reddit.py` | reddit |
| `auto/filter_reject_black.py` | `auto/legacy-python/filter_reject_black.py` | reject-black |
| `auto/filter_reject_desktop.py` | `auto/legacy-python/filter_reject_desktop.py` | reject-desktop |
| `auto/filter_reject_white.py` | `auto/legacy-python/filter_reject_white.py` | reject-white |
| `auto/filter_streaming.py` | `auto/legacy-python/filter_streaming.py` | streaming |
| `auto/filter_twitter.py` | `auto/legacy-python/filter_twitter.py` | twitter |
| `auto/filter_youtube.py` | `auto/legacy-python/filter_youtube.py` | youtube |
| `auto/convert_file_json.py` | `auto/legacy-python/convert_file_json.py` | config/tasks/*.yaml + sing-box 适配器 |
| `auto/convert_file_yaml.py` | `auto/legacy-python/convert_file_yaml.py` | config/tasks/*.yaml + mihomo 适配器 |
| `auto/convert_ruleset.py` | `auto/legacy-python/convert_ruleset.py` | upstream.sing-box + 原生导入 |
| `auto/convert_sukka_rules_to_yaml.py` | `auto/legacy-python/convert_sukka_rules_to_yaml.py` | upstream.mihomo + mihomo 适配器 |
| `auto/General/__init__.py` | `auto/legacy-python/General/__init__.py` | rulekit.model / sources / filter 公共方法 |
| `auto/General/io.py` | `auto/legacy-python/General/io.py` | rulekit.model / sources / filter 公共方法 |
| `auto/General/rules.py` | `auto/legacy-python/General/rules.py` | rulekit.model / sources / filter 公共方法 |
| `auto/General/suffix_trie.py` | `auto/legacy-python/General/suffix_trie.py` | rulekit.model / sources / filter 公共方法 |
| `auto/General/domain_suffix.py` | `auto/legacy-python/General/domain_suffix.py` | rulekit.model / sources / filter 公共方法 |
| `auto/filter_cloudip.js` | `auto/legacy-node/filter_cloudip.js` | cloudip-* 配方；filter/cidr/ |
| `auto/filter_rejectip.js` | `auto/legacy-node/filter_rejectip.js` | rejectip 配方；filter/cidr/ |
| `package.json` | `auto/legacy-node/package.json` | rulekit/filter/cidr/package.json |
| `package-lock.json` | `auto/legacy-node/package-lock.json` | rulekit/filter/cidr/package-lock.json |
| `requirements.txt` | `auto/legacy-python/requirements.txt` | Rules v2 使用 auto/General/requirements.txt；根依赖表保留 Anywhere 所需依赖 |

表中普通任务对应 `auto/General/config/tasks/<名称>.yaml`，regional-* 对应 config/regional 下同名 YAML。旧脚本内的历史来源 URL、过滤常量和注释保留用于比较；运行配置以当前 YAML 为准。

## 可以整体删除的条件

1. 当前版本的完整预览与正式发布已验证，订阅路径、provider behavior 和允许的转换例外符合预期。
2. 不再需要旧实现用于对比；已保留需要的 Git 历史或备份引用。
3. 运行完整 Python/Node 回归和 examples；再运行 `python auto/General/tools/check_independence.py`。该工具只复制活动包、配置和必要输入，不复制归档，然后执行 --plan 与真实 local 构建。
4. 在独立分支删除上述历史目录（包括 legacy-config），检查 diff 和 CI 后合并。不要删除 rulekit/filter/cidr 的活动依赖，也不要把 rules/manual 或上游原始快照误当成旧脚本。

归档目录不是可直接执行的备用入口。部分旧脚本依据 __file__ 推导路径；回退时应在独立 checkout 按映射恢复原位置，并配套恢复历史工作流和配置。恢复后的旧写入任务不能与新流水线同时启用。

`.github/workflows/` 中的 Rules v2、Rules documentation、Anywhere、GeoIP 和同步流程属于活动工作流，不能随归档一并删除。

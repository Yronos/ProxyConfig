# sing-box Routing Rule Sets

共 111 个规则集，750,821 条匹配值，主动剔除 ≥ 222,457 条，转换跳过 2 条。

统计仅包含本轮构建产物；不同规则集之间未全局去重。

REMOVED 统计当前任务及转换过滤的主动剔除，包含类型、精确/覆盖/包含匹配、国家变体和标记清理；不含去重、覆盖合并或依赖任务已完成的筛选。SKIPPED 仅指无法转换的源规则。

CIDR 集合运算、只读取已有产物的 local 预览或缺少筛选记录时，REMOVED 显示 —；汇总 ≥ 仅累计已知项。

RULES 按 JSON 中各匹配字段的值计数，递归统计逻辑子规则；不计算 type/mode/invert，不按顶层 rules 对象数计数，也不展开或改变 AND/OR 语义。JSON/SRS 只计一次。

| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED | FILES |
| --- | --- | ---: | ---: | ---: | --- |
| [Bahamut](Bahamut.json) | 任务 bahamut | 5 | 0 | 0 | [JSON](Bahamut.json) / [SRS](Bahamut.srs) |
| [Biliintl](Biliintl.json) | 任务 biliintl | 12 | 0 | 0 | [JSON](Biliintl.json) / [SRS](Biliintl.srs) |
| [CloudIP/aliyun_non_china](CloudIP/aliyun_non_china.json) | 任务 cloudip-aliyun | 151 | — | 0 | [JSON](CloudIP/aliyun_non_china.json) / [SRS](CloudIP/aliyun_non_china.srs) |
| [CloudIP/bytedance_non_china](CloudIP/bytedance_non_china.json) | 任务 cloudip-bytedance | 86 | — | 0 | [JSON](CloudIP/bytedance_non_china.json) / [SRS](CloudIP/bytedance_non_china.srs) |
| [CloudIP/huawei_non_china](CloudIP/huawei_non_china.json) | 任务 cloudip-huawei | 48 | — | 0 | [JSON](CloudIP/huawei_non_china.json) / [SRS](CloudIP/huawei_non_china.srs) |
| [CloudIP/tencent_non_china](CloudIP/tencent_non_china.json) | 任务 cloudip-tencent | 305 | — | 0 | [JSON](CloudIP/tencent_non_china.json) / [SRS](CloudIP/tencent_non_china.srs) |
| [DirectSupplements](DirectSupplements.json) | 任务 directsupplements | 101 | 0 | 0 | [JSON](DirectSupplements.json) / [SRS](DirectSupplements.srs) |
| [ForceDirect](ForceDirect.json) | 任务 forcedirect | 22 | 0 | 0 | [JSON](ForceDirect.json) / [SRS](ForceDirect.srs) |
| [Google](Google.json) | 任务 regional-mihomo-google | 444 | 257 | 0 | [JSON](Google.json) / [SRS](Google.srs) |
| [ProxyDownload](ProxyDownload.json) | 任务 proxydownload | 24 | 0 | 0 | [JSON](ProxyDownload.json) / [SRS](ProxyDownload.srs) |
| [ProxyForum](ProxyForum.json) | 任务 proxyforum | 28 | 0 | 0 | [JSON](ProxyForum.json) / [SRS](ProxyForum.srs) |
| [ProxyHK](ProxyHK.json) | 任务 proxyhk | 54 | 0 | 0 | [JSON](ProxyHK.json) / [SRS](ProxyHK.srs) |
| [ProxyJP](ProxyJP.json) | 任务 proxyjp | 17 | 0 | 0 | [JSON](ProxyJP.json) / [SRS](ProxyJP.srs) |
| [ProxyMusic](ProxyMusic.json) | 任务 proxymusic | 42 | 0 | 0 | [JSON](ProxyMusic.json) / [SRS](ProxyMusic.srs) |
| [ProxyUS](ProxyUS.json) | 任务 proxyus | 69 | 0 | 0 | [JSON](ProxyUS.json) / [SRS](ProxyUS.srs) |
| [RejectDesktop](RejectDesktop.json) | 任务 reject-desktop | 1,977 | 147,326 | 0 | [JSON](RejectDesktop.json) / [SRS](RejectDesktop.srs) |
| [RejectIP/sukka_reject_ip_contain_china](RejectIP/sukka_reject_ip_contain_china.json) | 任务 rejectip | 147 | — | 0 | [JSON](RejectIP/sukka_reject_ip_contain_china.json) / [SRS](RejectIP/sukka_reject_ip_contain_china.srs) |
| [RejectSupplements](RejectSupplements.json) | 任务 adavenue | 762 | 235 | 0 | [JSON](RejectSupplements.json) / [SRS](RejectSupplements.srs) |
| [YouTube](YouTube.json) | 任务 regional-mihomo-youtube | 37 | 146 | 0 | [JSON](YouTube.json) / [SRS](YouTube.srs) |
| [cf_preferred](cf_preferred.json) | 任务 cf-preferred | 9 | 0 | 0 | [JSON](cf_preferred.json) / [SRS](cf_preferred.srs) |
| [lite/AI](lite/AI.json) | 任务 ai | 58 | 3 | 1 | [JSON](lite/AI.json) / [SRS](lite/AI.srs) |
| [lite/Amazon](lite/Amazon.json) | 任务 amazon | 118 | 35 | 1 | [JSON](lite/Amazon.json) / [SRS](lite/Amazon.srs) |
| [lite/Bilibili](lite/Bilibili.json) | 任务 bilibili | 6 | 0 | 0 | [JSON](lite/Bilibili.json) / [SRS](lite/Bilibili.srs) |
| [lite/CDN](lite/CDN.json) | 任务 cdn | 358 | 4,342 | 0 | [JSON](lite/CDN.json) / [SRS](lite/CDN.srs) |
| [lite/Cloudflare](lite/Cloudflare.json) | 任务 cloudflare | 39 | 5 | 0 | [JSON](lite/Cloudflare.json) / [SRS](lite/Cloudflare.srs) |
| [lite/Discord](lite/Discord.json) | 任务 discord | 25 | 4 | 0 | [JSON](lite/Discord.json) / [SRS](lite/Discord.srs) |
| [lite/Domestic](lite/Domestic.json) | 任务 domestic | 868 | 11 | 0 | [JSON](lite/Domestic.json) / [SRS](lite/Domestic.srs) |
| [lite/GitHub](lite/GitHub.json) | 任务 github | 25 | 6 | 0 | [JSON](lite/GitHub.json) / [SRS](lite/GitHub.srs) |
| [lite/Global](lite/Global.json) | 任务 global | 1,147 | 135 | 0 | [JSON](lite/Global.json) / [SRS](lite/Global.srs) |
| [lite/Google](lite/Google.json) | 任务 google | 314 | 127 | 0 | [JSON](lite/Google.json) / [SRS](lite/Google.srs) |
| [lite/Lan](lite/Lan.json) | 任务 lan | 31 | 19 | 0 | [JSON](lite/Lan.json) / [SRS](lite/Lan.srs) |
| [lite/Meta](lite/Meta.json) | 任务 facebook | 43 | 522 | 0 | [JSON](lite/Meta.json) / [SRS](lite/Meta.srs) |
| [lite/Microsoft](lite/Microsoft.json) | 任务 microsoft | 87 | 4 | 0 | [JSON](lite/Microsoft.json) / [SRS](lite/Microsoft.srs) |
| [lite/Reddit](lite/Reddit.json) | 任务 reddit | 5 | 3 | 0 | [JSON](lite/Reddit.json) / [SRS](lite/Reddit.srs) |
| [lite/Streaming](lite/Streaming.json) | 任务 streaming | 227 | 109 | 0 | [JSON](lite/Streaming.json) / [SRS](lite/Streaming.srs) |
| [lite/Twitter](lite/Twitter.json) | 任务 twitter | 24 | 9 | 0 | [JSON](lite/Twitter.json) / [SRS](lite/Twitter.srs) |
| [lite/YouTube](lite/YouTube.json) | 任务 youtube | 15 | 29 | 0 | [JSON](lite/YouTube.json) / [SRS](lite/YouTube.srs) |
| [lite/connectivity_check](lite/connectivity_check.json) | 任务 connectivity-check | 20 | 8 | 0 | [JSON](lite/connectivity_check.json) / [SRS](lite/connectivity_check.srs) |
| [lite/reject](lite/reject.json) | 任务 reject-white | 80,184 | 69,119 | 0 | [JSON](lite/reject.json) / [SRS](lite/reject.srs) |
| [manual/test](manual/test.json) | 手写原生规则 | 2 | 0 | 0 | [JSON](manual/test.json) / [SRS](manual/test.srs) |
| [rule-set/apple_cdn](rule-set/apple_cdn.json) | 任务 domainset-apple_cdn | 159 | 1 | 0 | [JSON](rule-set/apple_cdn.json) / [SRS](rule-set/apple_cdn.srs) |
| [rule-set/cdn](rule-set/cdn.json) | 任务 domainset-cdn | 4,699 | 1 | 0 | [JSON](rule-set/cdn.json) / [SRS](rule-set/cdn.srs) |
| [rule-set/download](rule-set/download.json) | 任务 domainset-download | 1,970 | 1 | 0 | [JSON](rule-set/download.json) / [SRS](rule-set/download.srs) |
| [sukka/domainset/apple_cdn](sukka/domainset/apple_cdn.json) | Sukka 原生导入 | 159 | — | 0 | [JSON](sukka/domainset/apple_cdn.json) / [SRS](sukka/domainset/apple_cdn.srs) |
| [sukka/domainset/cdn](sukka/domainset/cdn.json) | Sukka 原生导入 | 4,699 | — | 0 | [JSON](sukka/domainset/cdn.json) / [SRS](sukka/domainset/cdn.srs) |
| [sukka/domainset/download](sukka/domainset/download.json) | Sukka 原生导入 | 1,970 | — | 0 | [JSON](sukka/domainset/download.json) / [SRS](sukka/domainset/download.srs) |
| [sukka/domainset/game-download](sukka/domainset/game-download.json) | Sukka 原生导入 | 52 | — | 0 | [JSON](sukka/domainset/game-download.json) / [SRS](sukka/domainset/game-download.srs) |
| [sukka/domainset/icloud_private_relay](sukka/domainset/icloud_private_relay.json) | Sukka 原生导入 | 6 | — | 0 | [JSON](sukka/domainset/icloud_private_relay.json) / [SRS](sukka/domainset/icloud_private_relay.srs) |
| [sukka/domainset/reject](sukka/domainset/reject.json) | Sukka 原生导入 | 149,518 | — | 0 | [JSON](sukka/domainset/reject.json) / [SRS](sukka/domainset/reject.srs) |
| [sukka/domainset/reject_extra](sukka/domainset/reject_extra.json) | Sukka 原生导入 | 359,304 | — | 0 | [JSON](sukka/domainset/reject_extra.json) / [SRS](sukka/domainset/reject_extra.srs) |
| [sukka/domainset/reject_phishing](sukka/domainset/reject_phishing.json) | Sukka 原生导入 | 126,411 | — | 0 | [JSON](sukka/domainset/reject_phishing.json) / [SRS](sukka/domainset/reject_phishing.srs) |
| [sukka/domainset/speedtest](sukka/domainset/speedtest.json) | Sukka 原生导入 | 3,522 | — | 0 | [JSON](sukka/domainset/speedtest.json) / [SRS](sukka/domainset/speedtest.srs) |
| [sukka/ip/ai](sukka/ip/ai.json) | Sukka 原生导入 | 575 | — | 0 | [JSON](sukka/ip/ai.json) / [SRS](sukka/ip/ai.srs) |
| [sukka/ip/apple_services](sukka/ip/apple_services.json) | Sukka 原生导入 | 10 | — | 0 | [JSON](sukka/ip/apple_services.json) / [SRS](sukka/ip/apple_services.srs) |
| [sukka/ip/cdn](sukka/ip/cdn.json) | Sukka 原生导入 | 3 | — | 0 | [JSON](sukka/ip/cdn.json) / [SRS](sukka/ip/cdn.srs) |
| [sukka/ip/china_ip](sukka/ip/china_ip.json) | Sukka 原生导入 | 3,880 | — | 0 | [JSON](sukka/ip/china_ip.json) / [SRS](sukka/ip/china_ip.srs) |
| [sukka/ip/china_ip_ipv6](sukka/ip/china_ip_ipv6.json) | Sukka 原生导入 | 1,284 | — | 0 | [JSON](sukka/ip/china_ip_ipv6.json) / [SRS](sukka/ip/china_ip_ipv6.srs) |
| [sukka/ip/domestic](sukka/ip/domestic.json) | Sukka 原生导入 | 2 | — | 0 | [JSON](sukka/ip/domestic.json) / [SRS](sukka/ip/domestic.srs) |
| [sukka/ip/download](sukka/ip/download.json) | Sukka 原生导入 | 11 | — | 0 | [JSON](sukka/ip/download.json) / [SRS](sukka/ip/download.srs) |
| [sukka/ip/lan](sukka/ip/lan.json) | Sukka 原生导入 | 11 | — | 0 | [JSON](sukka/ip/lan.json) / [SRS](sukka/ip/lan.srs) |
| [sukka/ip/neteasemusic](sukka/ip/neteasemusic.json) | Sukka 原生导入 | 17 | — | 0 | [JSON](sukka/ip/neteasemusic.json) / [SRS](sukka/ip/neteasemusic.srs) |
| [sukka/ip/reject](sukka/ip/reject.json) | Sukka 原生导入 | 763 | — | 0 | [JSON](sukka/ip/reject.json) / [SRS](sukka/ip/reject.srs) |
| [sukka/ip/stream](sukka/ip/stream.json) | Sukka 原生导入 | 19 | — | 0 | [JSON](sukka/ip/stream.json) / [SRS](sukka/ip/stream.srs) |
| [sukka/ip/stream_biliintl](sukka/ip/stream_biliintl.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_biliintl.json) / [SRS](sukka/ip/stream_biliintl.srs) |
| [sukka/ip/stream_eu](sukka/ip/stream_eu.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_eu.json) / [SRS](sukka/ip/stream_eu.srs) |
| [sukka/ip/stream_hk](sukka/ip/stream_hk.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_hk.json) / [SRS](sukka/ip/stream_hk.srs) |
| [sukka/ip/stream_jp](sukka/ip/stream_jp.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_jp.json) / [SRS](sukka/ip/stream_jp.srs) |
| [sukka/ip/stream_kr](sukka/ip/stream_kr.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_kr.json) / [SRS](sukka/ip/stream_kr.srs) |
| [sukka/ip/stream_tw](sukka/ip/stream_tw.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_tw.json) / [SRS](sukka/ip/stream_tw.srs) |
| [sukka/ip/stream_us](sukka/ip/stream_us.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/stream_us.json) / [SRS](sukka/ip/stream_us.srs) |
| [sukka/ip/telegram](sukka/ip/telegram.json) | Sukka 原生导入 | 14 | — | 0 | [JSON](sukka/ip/telegram.json) / [SRS](sukka/ip/telegram.srs) |
| [sukka/ip/telegram_asn](sukka/ip/telegram_asn.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/ip/telegram_asn.json) / [SRS](sukka/ip/telegram_asn.srs) |
| [sukka/ip/teleproto](sukka/ip/teleproto.json) | Sukka 原生导入 | 14 | — | 0 | [JSON](sukka/ip/teleproto.json) / [SRS](sukka/ip/teleproto.srs) |
| [sukka/non_ip/ai](sukka/non_ip/ai.json) | Sukka 原生导入 | 59 | — | 0 | [JSON](sukka/non_ip/ai.json) / [SRS](sukka/non_ip/ai.srs) |
| [sukka/non_ip/apple_cdn](sukka/non_ip/apple_cdn.json) | Sukka 原生导入 | 172 | — | 0 | [JSON](sukka/non_ip/apple_cdn.json) / [SRS](sukka/non_ip/apple_cdn.srs) |
| [sukka/non_ip/apple_cn](sukka/non_ip/apple_cn.json) | Sukka 原生导入 | 9 | — | 0 | [JSON](sukka/non_ip/apple_cn.json) / [SRS](sukka/non_ip/apple_cn.srs) |
| [sukka/non_ip/apple_intelligence](sukka/non_ip/apple_intelligence.json) | Sukka 原生导入 | 5 | — | 0 | [JSON](sukka/non_ip/apple_intelligence.json) / [SRS](sukka/non_ip/apple_intelligence.srs) |
| [sukka/non_ip/apple_services](sukka/non_ip/apple_services.json) | Sukka 原生导入 | 17 | — | 0 | [JSON](sukka/non_ip/apple_services.json) / [SRS](sukka/non_ip/apple_services.srs) |
| [sukka/non_ip/cdn](sukka/non_ip/cdn.json) | Sukka 原生导入 | 24 | — | 0 | [JSON](sukka/non_ip/cdn.json) / [SRS](sukka/non_ip/cdn.srs) |
| [sukka/non_ip/cloudmounter](sukka/non_ip/cloudmounter.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/non_ip/cloudmounter.json) / [SRS](sukka/non_ip/cloudmounter.srs) |
| [sukka/non_ip/direct](sukka/non_ip/direct.json) | Sukka 原生导入 | 182 | — | 0 | [JSON](sukka/non_ip/direct.json) / [SRS](sukka/non_ip/direct.srs) |
| [sukka/non_ip/domestic](sukka/non_ip/domestic.json) | Sukka 原生导入 | 874 | — | 0 | [JSON](sukka/non_ip/domestic.json) / [SRS](sukka/non_ip/domestic.srs) |
| [sukka/non_ip/domestic_cdn](sukka/non_ip/domestic_cdn.json) | Sukka 原生导入 | 44 | — | 0 | [JSON](sukka/non_ip/domestic_cdn.json) / [SRS](sukka/non_ip/domestic_cdn.srs) |
| [sukka/non_ip/download](sukka/non_ip/download.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/non_ip/download.json) / [SRS](sukka/non_ip/download.srs) |
| [sukka/non_ip/gitlab](sukka/non_ip/gitlab.json) | Sukka 原生导入 | 1 | — | 0 | [JSON](sukka/non_ip/gitlab.json) / [SRS](sukka/non_ip/gitlab.srs) |
| [sukka/non_ip/global](sukka/non_ip/global.json) | Sukka 原生导入 | 1,277 | — | 0 | [JSON](sukka/non_ip/global.json) / [SRS](sukka/non_ip/global.srs) |
| [sukka/non_ip/lan](sukka/non_ip/lan.json) | Sukka 原生导入 | 49 | — | 0 | [JSON](sukka/non_ip/lan.json) / [SRS](sukka/non_ip/lan.srs) |
| [sukka/non_ip/microsoft](sukka/non_ip/microsoft.json) | Sukka 原生导入 | 83 | — | 0 | [JSON](sukka/non_ip/microsoft.json) / [SRS](sukka/non_ip/microsoft.srs) |
| [sukka/non_ip/microsoft_cdn](sukka/non_ip/microsoft_cdn.json) | Sukka 原生导入 | 50 | — | 0 | [JSON](sukka/non_ip/microsoft_cdn.json) / [SRS](sukka/non_ip/microsoft_cdn.srs) |
| [sukka/non_ip/my_direct](sukka/non_ip/my_direct.json) | Sukka 原生导入 | 1 | — | 0 | [JSON](sukka/non_ip/my_direct.json) / [SRS](sukka/non_ip/my_direct.srs) |
| [sukka/non_ip/my_git](sukka/non_ip/my_git.json) | Sukka 原生导入 | 7 | — | 0 | [JSON](sukka/non_ip/my_git.json) / [SRS](sukka/non_ip/my_git.srs) |
| [sukka/non_ip/my_plus](sukka/non_ip/my_plus.json) | Sukka 原生导入 | 15 | — | 0 | [JSON](sukka/non_ip/my_plus.json) / [SRS](sukka/non_ip/my_plus.srs) |
| [sukka/non_ip/my_proxy](sukka/non_ip/my_proxy.json) | Sukka 原生导入 | 16 | — | 0 | [JSON](sukka/non_ip/my_proxy.json) / [SRS](sukka/non_ip/my_proxy.srs) |
| [sukka/non_ip/my_reject](sukka/non_ip/my_reject.json) | Sukka 原生导入 | 48 | — | 0 | [JSON](sukka/non_ip/my_reject.json) / [SRS](sukka/non_ip/my_reject.srs) |
| [sukka/non_ip/my_tw](sukka/non_ip/my_tw.json) | Sukka 原生导入 | 8 | — | 0 | [JSON](sukka/non_ip/my_tw.json) / [SRS](sukka/non_ip/my_tw.srs) |
| [sukka/non_ip/my_us](sukka/non_ip/my_us.json) | Sukka 原生导入 | 6 | — | 0 | [JSON](sukka/non_ip/my_us.json) / [SRS](sukka/non_ip/my_us.srs) |
| [sukka/non_ip/neteasemusic](sukka/non_ip/neteasemusic.json) | Sukka 原生导入 | 2 | — | 0 | [JSON](sukka/non_ip/neteasemusic.json) / [SRS](sukka/non_ip/neteasemusic.srs) |
| [sukka/non_ip/reject](sukka/non_ip/reject.json) | Sukka 原生导入 | 352 | — | 0 | [JSON](sukka/non_ip/reject.json) / [SRS](sukka/non_ip/reject.srs) |
| [sukka/non_ip/reject-drop](sukka/non_ip/reject-drop.json) | Sukka 原生导入 | 29 | — | 0 | [JSON](sukka/non_ip/reject-drop.json) / [SRS](sukka/non_ip/reject-drop.srs) |
| [sukka/non_ip/reject-no-drop](sukka/non_ip/reject-no-drop.json) | Sukka 原生导入 | 43 | — | 0 | [JSON](sukka/non_ip/reject-no-drop.json) / [SRS](sukka/non_ip/reject-no-drop.srs) |
| [sukka/non_ip/reject-url-regex](sukka/non_ip/reject-url-regex.json) | Sukka 原生导入 | 0 | — | 0 | [JSON](sukka/non_ip/reject-url-regex.json) / [SRS](sukka/non_ip/reject-url-regex.srs) |
| [sukka/non_ip/sogouinput](sukka/non_ip/sogouinput.json) | Sukka 原生导入 | 9 | — | 0 | [JSON](sukka/non_ip/sogouinput.json) / [SRS](sukka/non_ip/sogouinput.srs) |
| [sukka/non_ip/stream](sukka/non_ip/stream.json) | Sukka 原生导入 | 272 | — | 0 | [JSON](sukka/non_ip/stream.json) / [SRS](sukka/non_ip/stream.srs) |
| [sukka/non_ip/stream_biliintl](sukka/non_ip/stream_biliintl.json) | Sukka 原生导入 | 6 | — | 0 | [JSON](sukka/non_ip/stream_biliintl.json) / [SRS](sukka/non_ip/stream_biliintl.srs) |
| [sukka/non_ip/stream_eu](sukka/non_ip/stream_eu.json) | Sukka 原生导入 | 8 | — | 0 | [JSON](sukka/non_ip/stream_eu.json) / [SRS](sukka/non_ip/stream_eu.srs) |
| [sukka/non_ip/stream_hk](sukka/non_ip/stream_hk.json) | Sukka 原生导入 | 29 | — | 0 | [JSON](sukka/non_ip/stream_hk.json) / [SRS](sukka/non_ip/stream_hk.srs) |
| [sukka/non_ip/stream_jp](sukka/non_ip/stream_jp.json) | Sukka 原生导入 | 25 | — | 0 | [JSON](sukka/non_ip/stream_jp.json) / [SRS](sukka/non_ip/stream_jp.srs) |
| [sukka/non_ip/stream_kr](sukka/non_ip/stream_kr.json) | Sukka 原生导入 | 2 | — | 0 | [JSON](sukka/non_ip/stream_kr.json) / [SRS](sukka/non_ip/stream_kr.srs) |
| [sukka/non_ip/stream_tw](sukka/non_ip/stream_tw.json) | Sukka 原生导入 | 33 | — | 0 | [JSON](sukka/non_ip/stream_tw.json) / [SRS](sukka/non_ip/stream_tw.srs) |
| [sukka/non_ip/stream_us](sukka/non_ip/stream_us.json) | Sukka 原生导入 | 42 | — | 0 | [JSON](sukka/non_ip/stream_us.json) / [SRS](sukka/non_ip/stream_us.srs) |
| [sukka/non_ip/telegram](sukka/non_ip/telegram.json) | Sukka 原生导入 | 14 | — | 0 | [JSON](sukka/non_ip/telegram.json) / [SRS](sukka/non_ip/telegram.srs) |

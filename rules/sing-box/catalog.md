# sing-box Routing Rule Sets

共 111 个规则集，757,631 条匹配值，主动剔除 ≥ 231,495 条，转换跳过 1 条。

统计仅包含本轮构建产物；不同规则集之间未全局去重。

REMOVED 统计当前任务及转换过滤的主动剔除，包含类型、精确/覆盖/包含匹配、国家变体和标记清理；不含去重、覆盖合并或依赖任务已完成的筛选。SKIPPED 仅指无法转换的源规则。

CIDR 集合运算、只读取已有产物的 local 预览或缺少筛选记录时，REMOVED 显示 —；汇总 ≥ 仅累计已知项。

RULES 按 JSON 中各匹配字段的值计数，递归统计逻辑子规则；不计算 type/mode/invert，不按顶层 rules 对象数计数，也不展开或改变 AND/OR 语义。JSON/SRS 只计一次。

| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED | FILES |
| --- | --- | ---: | ---: | ---: | --- |
| [Biliintl](Biliintl.json) | 任务 biliintl | 12 | 0 | 0 | [JSON](Biliintl.json) / [SRS](Biliintl.srs) |
| [CloudIP/aliyun_non_china](CloudIP/aliyun_non_china.json) | 任务 cloudip-aliyun | 150 | — | 0 | [JSON](CloudIP/aliyun_non_china.json) / [SRS](CloudIP/aliyun_non_china.srs) |
| [CloudIP/bytedance_non_china](CloudIP/bytedance_non_china.json) | 任务 cloudip-bytedance | 91 | — | 0 | [JSON](CloudIP/bytedance_non_china.json) / [SRS](CloudIP/bytedance_non_china.srs) |
| [CloudIP/huawei_non_china](CloudIP/huawei_non_china.json) | 任务 cloudip-huawei | 46 | — | 0 | [JSON](CloudIP/huawei_non_china.json) / [SRS](CloudIP/huawei_non_china.srs) |
| [CloudIP/tencent_non_china](CloudIP/tencent_non_china.json) | 任务 cloudip-tencent | 305 | — | 0 | [JSON](CloudIP/tencent_non_china.json) / [SRS](CloudIP/tencent_non_china.srs) |
| [DirectSupplements](DirectSupplements.json) | 任务 directsupplements | 101 | 0 | 0 | [JSON](DirectSupplements.json) / [SRS](DirectSupplements.srs) |
| [ForceDirect](ForceDirect.json) | 任务 forcedirect | 22 | 0 | 0 | [JSON](ForceDirect.json) / [SRS](ForceDirect.srs) |
| [Google](Google.json) | 任务 regional-mihomo-google | 444 | 257 | 0 | [JSON](Google.json) / [SRS](Google.srs) |
| [ProxyDownload](ProxyDownload.json) | 任务 proxydownload | 27 | 0 | 0 | [JSON](ProxyDownload.json) / [SRS](ProxyDownload.srs) |
| [ProxyForum](ProxyForum.json) | 任务 proxyforum | 28 | 0 | 0 | [JSON](ProxyForum.json) / [SRS](ProxyForum.srs) |
| [ProxyHK](ProxyHK.json) | 任务 proxyhk | 57 | 0 | 0 | [JSON](ProxyHK.json) / [SRS](ProxyHK.srs) |
| [ProxyJP](ProxyJP.json) | 任务 proxyjp | 17 | 0 | 0 | [JSON](ProxyJP.json) / [SRS](ProxyJP.srs) |
| [ProxyMusic](ProxyMusic.json) | 任务 proxymusic | 41 | 0 | 0 | [JSON](ProxyMusic.json) / [SRS](ProxyMusic.srs) |
| [ProxyUS](ProxyUS.json) | 任务 proxyus | 70 | 0 | 0 | [JSON](ProxyUS.json) / [SRS](ProxyUS.srs) |
| [RejectDesktop](RejectDesktop.json) | 任务 reject-desktop | 1,990 | 153,724 | 0 | [JSON](RejectDesktop.json) / [SRS](RejectDesktop.srs) |
| [RejectIP/sukka_reject_ip_contain_china](RejectIP/sukka_reject_ip_contain_china.json) | 任务 rejectip | 147 | — | 0 | [JSON](RejectIP/sukka_reject_ip_contain_china.json) / [SRS](RejectIP/sukka_reject_ip_contain_china.srs) |
| [RejectSupplements](RejectSupplements.json) | 任务 adavenue | 783 | 248 | 0 | [JSON](RejectSupplements.json) / [SRS](RejectSupplements.srs) |
| [YouTube](YouTube.json) | 任务 regional-mihomo-youtube | 37 | 146 | 0 | [JSON](YouTube.json) / [SRS](YouTube.srs) |
| [cf_preferred](cf_preferred.json) | 任务 cf-preferred | 9 | 0 | 0 | [JSON](cf_preferred.json) / [SRS](cf_preferred.srs) |
| [lite/AI](lite/AI.json) | 任务 ai | 59 | 2 | 1 | [JSON](lite/AI.json) / [SRS](lite/AI.srs) |
| [lite/Bilibili](lite/Bilibili.json) | 任务 bilibili | 6 | 0 | 0 | [JSON](lite/Bilibili.json) / [SRS](lite/Bilibili.srs) |
| [lite/CDN](lite/CDN.json) | 任务 cdn | 358 | 4,353 | 0 | [JSON](lite/CDN.json) / [SRS](lite/CDN.srs) |
| [lite/Domestic](lite/Domestic.json) | 任务 domestic | 918 | 10 | 0 | [JSON](lite/Domestic.json) / [SRS](lite/Domestic.srs) |
| [lite/Global](lite/Global.json) | 任务 global | 1,152 | 129 | 0 | [JSON](lite/Global.json) / [SRS](lite/Global.srs) |
| [lite/Lan](lite/Lan.json) | 任务 lan | 31 | 18 | 0 | [JSON](lite/Lan.json) / [SRS](lite/Lan.srs) |
| [lite/Microsoft](lite/Microsoft.json) | 任务 microsoft | 87 | 3 | 0 | [JSON](lite/Microsoft.json) / [SRS](lite/Microsoft.srs) |
| [lite/Streaming](lite/Streaming.json) | 任务 streaming | 230 | 108 | 0 | [JSON](lite/Streaming.json) / [SRS](lite/Streaming.srs) |
| [lite/connectivity_check](lite/connectivity_check.json) | 任务 connectivity-check | 20 | 8 | 0 | [JSON](lite/connectivity_check.json) / [SRS](lite/connectivity_check.srs) |
| [lite/reject](lite/reject.json) | 任务 reject-white | 83,236 | 72,478 | 0 | [JSON](lite/reject.json) / [SRS](lite/reject.srs) |
| [manual-source/Amazon](manual-source/Amazon.json) | 任务 amazon | 18 | 0 | 0 | [JSON](manual-source/Amazon.json) / [SRS](manual-source/Amazon.srs) |
| [manual-source/Bahamut](manual-source/Bahamut.json) | 任务 bahamut | 5 | 0 | 0 | [JSON](manual-source/Bahamut.json) / [SRS](manual-source/Bahamut.srs) |
| [manual-source/Cloudflare](manual-source/Cloudflare.json) | 任务 cloudflare | 17 | 0 | 0 | [JSON](manual-source/Cloudflare.json) / [SRS](manual-source/Cloudflare.srs) |
| [manual-source/Discord](manual-source/Discord.json) | 任务 discord | 14 | 0 | 0 | [JSON](manual-source/Discord.json) / [SRS](manual-source/Discord.srs) |
| [manual-source/Epic](manual-source/Epic.json) | 任务 epic | 9 | 0 | 0 | [JSON](manual-source/Epic.json) / [SRS](manual-source/Epic.srs) |
| [manual-source/GitHub](manual-source/GitHub.json) | 任务 github | 17 | 0 | 0 | [JSON](manual-source/GitHub.json) / [SRS](manual-source/GitHub.srs) |
| [manual-source/Google](manual-source/Google.json) | 任务 google | 30 | 0 | 0 | [JSON](manual-source/Google.json) / [SRS](manual-source/Google.srs) |
| [manual-source/Meta](manual-source/Meta.json) | 任务 meta | 27 | 0 | 0 | [JSON](manual-source/Meta.json) / [SRS](manual-source/Meta.srs) |
| [manual-source/Reddit](manual-source/Reddit.json) | 任务 reddit | 8 | 0 | 0 | [JSON](manual-source/Reddit.json) / [SRS](manual-source/Reddit.srs) |
| [manual-source/Spotify](manual-source/Spotify.json) | 任务 spotify | 15 | 0 | 0 | [JSON](manual-source/Spotify.json) / [SRS](manual-source/Spotify.srs) |
| [manual-source/Steam](manual-source/Steam.json) | 任务 steam | 22 | 0 | 0 | [JSON](manual-source/Steam.json) / [SRS](manual-source/Steam.srs) |
| [manual-source/X](manual-source/X.json) | 任务 x | 6 | 0 | 0 | [JSON](manual-source/X.json) / [SRS](manual-source/X.srs) |
| [manual-source/YouTube](manual-source/YouTube.json) | 任务 youtube | 13 | 0 | 0 | [JSON](manual-source/YouTube.json) / [SRS](manual-source/YouTube.srs) |
| [manual/test](manual/test.json) | 手写原生规则 | 2 | 0 | 0 | [JSON](manual/test.json) / [SRS](manual/test.srs) |
| [sukka/domainset/apple_cdn](sukka/domainset/apple_cdn.json) | Sukka 原生导入 | 159 | 0 | 0 | [JSON](sukka/domainset/apple_cdn.json) / [SRS](sukka/domainset/apple_cdn.srs) |
| [sukka/domainset/cdn](sukka/domainset/cdn.json) | Sukka 原生导入 | 4,711 | 0 | 0 | [JSON](sukka/domainset/cdn.json) / [SRS](sukka/domainset/cdn.srs) |
| [sukka/domainset/download](sukka/domainset/download.json) | Sukka 原生导入 | 1,970 | 0 | 0 | [JSON](sukka/domainset/download.json) / [SRS](sukka/domainset/download.srs) |
| [sukka/domainset/game-download](sukka/domainset/game-download.json) | Sukka 原生导入 | 52 | 0 | 0 | [JSON](sukka/domainset/game-download.json) / [SRS](sukka/domainset/game-download.srs) |
| [sukka/domainset/icloud_private_relay](sukka/domainset/icloud_private_relay.json) | Sukka 原生导入 | 6 | 0 | 0 | [JSON](sukka/domainset/icloud_private_relay.json) / [SRS](sukka/domainset/icloud_private_relay.srs) |
| [sukka/domainset/reject](sukka/domainset/reject.json) | Sukka 原生导入 | 155,765 | 0 | 0 | [JSON](sukka/domainset/reject.json) / [SRS](sukka/domainset/reject.srs) |
| [sukka/domainset/reject_extra](sukka/domainset/reject_extra.json) | Sukka 原生导入 | 362,340 | 0 | 0 | [JSON](sukka/domainset/reject_extra.json) / [SRS](sukka/domainset/reject_extra.srs) |
| [sukka/domainset/reject_phishing](sukka/domainset/reject_phishing.json) | Sukka 原生导入 | 127,501 | 0 | 0 | [JSON](sukka/domainset/reject_phishing.json) / [SRS](sukka/domainset/reject_phishing.srs) |
| [sukka/domainset/speedtest](sukka/domainset/speedtest.json) | Sukka 原生导入 | 3,616 | 6 | 0 | [JSON](sukka/domainset/speedtest.json) / [SRS](sukka/domainset/speedtest.srs) |
| [sukka/ip/ai](sukka/ip/ai.json) | Sukka 原生导入 | 853 | 0 | 0 | [JSON](sukka/ip/ai.json) / [SRS](sukka/ip/ai.srs) |
| [sukka/ip/apple_services](sukka/ip/apple_services.json) | Sukka 原生导入 | 10 | 0 | 0 | [JSON](sukka/ip/apple_services.json) / [SRS](sukka/ip/apple_services.srs) |
| [sukka/ip/cdn](sukka/ip/cdn.json) | Sukka 原生导入 | 3 | 0 | 0 | [JSON](sukka/ip/cdn.json) / [SRS](sukka/ip/cdn.srs) |
| [sukka/ip/china_ip](sukka/ip/china_ip.json) | Sukka 原生导入 | 3,863 | 0 | 0 | [JSON](sukka/ip/china_ip.json) / [SRS](sukka/ip/china_ip.srs) |
| [sukka/ip/china_ip_ipv6](sukka/ip/china_ip_ipv6.json) | Sukka 原生导入 | 1,289 | 0 | 0 | [JSON](sukka/ip/china_ip_ipv6.json) / [SRS](sukka/ip/china_ip_ipv6.srs) |
| [sukka/ip/domestic](sukka/ip/domestic.json) | Sukka 原生导入 | 2 | 0 | 0 | [JSON](sukka/ip/domestic.json) / [SRS](sukka/ip/domestic.srs) |
| [sukka/ip/download](sukka/ip/download.json) | Sukka 原生导入 | 11 | 0 | 0 | [JSON](sukka/ip/download.json) / [SRS](sukka/ip/download.srs) |
| [sukka/ip/lan](sukka/ip/lan.json) | Sukka 原生导入 | 11 | 0 | 0 | [JSON](sukka/ip/lan.json) / [SRS](sukka/ip/lan.srs) |
| [sukka/ip/neteasemusic](sukka/ip/neteasemusic.json) | Sukka 原生导入 | 17 | 0 | 0 | [JSON](sukka/ip/neteasemusic.json) / [SRS](sukka/ip/neteasemusic.srs) |
| [sukka/ip/reject](sukka/ip/reject.json) | Sukka 原生导入 | 765 | 0 | 0 | [JSON](sukka/ip/reject.json) / [SRS](sukka/ip/reject.srs) |
| [sukka/ip/stream](sukka/ip/stream.json) | Sukka 原生导入 | 19 | 0 | 0 | [JSON](sukka/ip/stream.json) / [SRS](sukka/ip/stream.srs) |
| [sukka/ip/stream_biliintl](sukka/ip/stream_biliintl.json) | Sukka 原生导入 | 0 | 1 | 0 | [JSON](sukka/ip/stream_biliintl.json) / [SRS](sukka/ip/stream_biliintl.srs) |
| [sukka/ip/stream_eu](sukka/ip/stream_eu.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/stream_eu.json) / [SRS](sukka/ip/stream_eu.srs) |
| [sukka/ip/stream_hk](sukka/ip/stream_hk.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/stream_hk.json) / [SRS](sukka/ip/stream_hk.srs) |
| [sukka/ip/stream_jp](sukka/ip/stream_jp.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/stream_jp.json) / [SRS](sukka/ip/stream_jp.srs) |
| [sukka/ip/stream_kr](sukka/ip/stream_kr.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/stream_kr.json) / [SRS](sukka/ip/stream_kr.srs) |
| [sukka/ip/stream_tw](sukka/ip/stream_tw.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/stream_tw.json) / [SRS](sukka/ip/stream_tw.srs) |
| [sukka/ip/stream_us](sukka/ip/stream_us.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/stream_us.json) / [SRS](sukka/ip/stream_us.srs) |
| [sukka/ip/telegram](sukka/ip/telegram.json) | Sukka 原生导入 | 13 | 0 | 0 | [JSON](sukka/ip/telegram.json) / [SRS](sukka/ip/telegram.srs) |
| [sukka/ip/telegram_asn](sukka/ip/telegram_asn.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/ip/telegram_asn.json) / [SRS](sukka/ip/telegram_asn.srs) |
| [sukka/ip/teleproto](sukka/ip/teleproto.json) | Sukka 原生导入 | 14 | 2 | 0 | [JSON](sukka/ip/teleproto.json) / [SRS](sukka/ip/teleproto.srs) |
| [sukka/non_ip/ai](sukka/non_ip/ai.json) | Sukka 原生导入 | 60 | 0 | 0 | [JSON](sukka/non_ip/ai.json) / [SRS](sukka/non_ip/ai.srs) |
| [sukka/non_ip/apple_cdn](sukka/non_ip/apple_cdn.json) | Sukka 原生导入 | 172 | 1 | 0 | [JSON](sukka/non_ip/apple_cdn.json) / [SRS](sukka/non_ip/apple_cdn.srs) |
| [sukka/non_ip/apple_cn](sukka/non_ip/apple_cn.json) | Sukka 原生导入 | 9 | 0 | 0 | [JSON](sukka/non_ip/apple_cn.json) / [SRS](sukka/non_ip/apple_cn.srs) |
| [sukka/non_ip/apple_intelligence](sukka/non_ip/apple_intelligence.json) | Sukka 原生导入 | 5 | 0 | 0 | [JSON](sukka/non_ip/apple_intelligence.json) / [SRS](sukka/non_ip/apple_intelligence.srs) |
| [sukka/non_ip/apple_services](sukka/non_ip/apple_services.json) | Sukka 原生导入 | 17 | 0 | 0 | [JSON](sukka/non_ip/apple_services.json) / [SRS](sukka/non_ip/apple_services.srs) |
| [sukka/non_ip/cdn](sukka/non_ip/cdn.json) | Sukka 原生导入 | 24 | 0 | 0 | [JSON](sukka/non_ip/cdn.json) / [SRS](sukka/non_ip/cdn.srs) |
| [sukka/non_ip/cloudmounter](sukka/non_ip/cloudmounter.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/non_ip/cloudmounter.json) / [SRS](sukka/non_ip/cloudmounter.srs) |
| [sukka/non_ip/direct](sukka/non_ip/direct.json) | Sukka 原生导入 | 182 | 0 | 0 | [JSON](sukka/non_ip/direct.json) / [SRS](sukka/non_ip/direct.srs) |
| [sukka/non_ip/domestic](sukka/non_ip/domestic.json) | Sukka 原生导入 | 924 | 0 | 0 | [JSON](sukka/non_ip/domestic.json) / [SRS](sukka/non_ip/domestic.srs) |
| [sukka/non_ip/domestic_cdn](sukka/non_ip/domestic_cdn.json) | Sukka 原生导入 | 139 | 0 | 0 | [JSON](sukka/non_ip/domestic_cdn.json) / [SRS](sukka/non_ip/domestic_cdn.srs) |
| [sukka/non_ip/download](sukka/non_ip/download.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/non_ip/download.json) / [SRS](sukka/non_ip/download.srs) |
| [sukka/non_ip/gitlab](sukka/non_ip/gitlab.json) | Sukka 原生导入 | 1 | 0 | 0 | [JSON](sukka/non_ip/gitlab.json) / [SRS](sukka/non_ip/gitlab.srs) |
| [sukka/non_ip/global](sukka/non_ip/global.json) | Sukka 原生导入 | 1,277 | 0 | 0 | [JSON](sukka/non_ip/global.json) / [SRS](sukka/non_ip/global.srs) |
| [sukka/non_ip/lan](sukka/non_ip/lan.json) | Sukka 原生导入 | 49 | 0 | 0 | [JSON](sukka/non_ip/lan.json) / [SRS](sukka/non_ip/lan.srs) |
| [sukka/non_ip/microsoft](sukka/non_ip/microsoft.json) | Sukka 原生导入 | 83 | 0 | 0 | [JSON](sukka/non_ip/microsoft.json) / [SRS](sukka/non_ip/microsoft.srs) |
| [sukka/non_ip/microsoft_cdn](sukka/non_ip/microsoft_cdn.json) | Sukka 原生导入 | 47 | 0 | 0 | [JSON](sukka/non_ip/microsoft_cdn.json) / [SRS](sukka/non_ip/microsoft_cdn.srs) |
| [sukka/non_ip/my_direct](sukka/non_ip/my_direct.json) | Sukka 原生导入 | 1 | 0 | 0 | [JSON](sukka/non_ip/my_direct.json) / [SRS](sukka/non_ip/my_direct.srs) |
| [sukka/non_ip/my_git](sukka/non_ip/my_git.json) | Sukka 原生导入 | 7 | 0 | 0 | [JSON](sukka/non_ip/my_git.json) / [SRS](sukka/non_ip/my_git.srs) |
| [sukka/non_ip/my_plus](sukka/non_ip/my_plus.json) | Sukka 原生导入 | 15 | 0 | 0 | [JSON](sukka/non_ip/my_plus.json) / [SRS](sukka/non_ip/my_plus.srs) |
| [sukka/non_ip/my_proxy](sukka/non_ip/my_proxy.json) | Sukka 原生导入 | 16 | 0 | 0 | [JSON](sukka/non_ip/my_proxy.json) / [SRS](sukka/non_ip/my_proxy.srs) |
| [sukka/non_ip/my_reject](sukka/non_ip/my_reject.json) | Sukka 原生导入 | 48 | 0 | 0 | [JSON](sukka/non_ip/my_reject.json) / [SRS](sukka/non_ip/my_reject.srs) |
| [sukka/non_ip/my_tw](sukka/non_ip/my_tw.json) | Sukka 原生导入 | 8 | 0 | 0 | [JSON](sukka/non_ip/my_tw.json) / [SRS](sukka/non_ip/my_tw.srs) |
| [sukka/non_ip/my_us](sukka/non_ip/my_us.json) | Sukka 原生导入 | 6 | 0 | 0 | [JSON](sukka/non_ip/my_us.json) / [SRS](sukka/non_ip/my_us.srs) |
| [sukka/non_ip/neteasemusic](sukka/non_ip/neteasemusic.json) | Sukka 原生导入 | 2 | 0 | 0 | [JSON](sukka/non_ip/neteasemusic.json) / [SRS](sukka/non_ip/neteasemusic.srs) |
| [sukka/non_ip/reject](sukka/non_ip/reject.json) | Sukka 原生导入 | 359 | 0 | 0 | [JSON](sukka/non_ip/reject.json) / [SRS](sukka/non_ip/reject.srs) |
| [sukka/non_ip/reject-drop](sukka/non_ip/reject-drop.json) | Sukka 原生导入 | 30 | 0 | 0 | [JSON](sukka/non_ip/reject-drop.json) / [SRS](sukka/non_ip/reject-drop.srs) |
| [sukka/non_ip/reject-no-drop](sukka/non_ip/reject-no-drop.json) | Sukka 原生导入 | 43 | 0 | 0 | [JSON](sukka/non_ip/reject-no-drop.json) / [SRS](sukka/non_ip/reject-no-drop.srs) |
| [sukka/non_ip/reject-url-regex](sukka/non_ip/reject-url-regex.json) | Sukka 原生导入 | 0 | 0 | 0 | [JSON](sukka/non_ip/reject-url-regex.json) / [SRS](sukka/non_ip/reject-url-regex.srs) |
| [sukka/non_ip/sogouinput](sukka/non_ip/sogouinput.json) | Sukka 原生导入 | 9 | 0 | 0 | [JSON](sukka/non_ip/sogouinput.json) / [SRS](sukka/non_ip/sogouinput.srs) |
| [sukka/non_ip/stream](sukka/non_ip/stream.json) | Sukka 原生导入 | 275 | 0 | 0 | [JSON](sukka/non_ip/stream.json) / [SRS](sukka/non_ip/stream.srs) |
| [sukka/non_ip/stream_biliintl](sukka/non_ip/stream_biliintl.json) | Sukka 原生导入 | 6 | 1 | 0 | [JSON](sukka/non_ip/stream_biliintl.json) / [SRS](sukka/non_ip/stream_biliintl.srs) |
| [sukka/non_ip/stream_eu](sukka/non_ip/stream_eu.json) | Sukka 原生导入 | 8 | 0 | 0 | [JSON](sukka/non_ip/stream_eu.json) / [SRS](sukka/non_ip/stream_eu.srs) |
| [sukka/non_ip/stream_hk](sukka/non_ip/stream_hk.json) | Sukka 原生导入 | 29 | 0 | 0 | [JSON](sukka/non_ip/stream_hk.json) / [SRS](sukka/non_ip/stream_hk.srs) |
| [sukka/non_ip/stream_jp](sukka/non_ip/stream_jp.json) | Sukka 原生导入 | 25 | 0 | 0 | [JSON](sukka/non_ip/stream_jp.json) / [SRS](sukka/non_ip/stream_jp.srs) |
| [sukka/non_ip/stream_kr](sukka/non_ip/stream_kr.json) | Sukka 原生导入 | 2 | 0 | 0 | [JSON](sukka/non_ip/stream_kr.json) / [SRS](sukka/non_ip/stream_kr.srs) |
| [sukka/non_ip/stream_tw](sukka/non_ip/stream_tw.json) | Sukka 原生导入 | 33 | 0 | 0 | [JSON](sukka/non_ip/stream_tw.json) / [SRS](sukka/non_ip/stream_tw.srs) |
| [sukka/non_ip/stream_us](sukka/non_ip/stream_us.json) | Sukka 原生导入 | 39 | 0 | 0 | [JSON](sukka/non_ip/stream_us.json) / [SRS](sukka/non_ip/stream_us.srs) |
| [sukka/non_ip/telegram](sukka/non_ip/telegram.json) | Sukka 原生导入 | 14 | 0 | 0 | [JSON](sukka/non_ip/telegram.json) / [SRS](sukka/non_ip/telegram.srs) |

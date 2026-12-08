# mihomo Routing Rule Sets

共 111 个规则集，755,613 条规则，主动剔除 ≥ 224,672 条，转换跳过 2 条。

统计仅包含本轮构建产物；不同规则集之间未全局去重。

REMOVED 统计当前任务及转换过滤的主动剔除，包含类型、精确/覆盖/包含匹配、国家变体和标记清理；不含去重、覆盖合并或依赖任务已完成的筛选。SKIPPED 仅指无法转换的源规则。

CIDR 集合运算、只读取已有产物的 local 预览或缺少筛选记录时，REMOVED 显示 —；汇总 ≥ 仅累计已知项。

RULES 按完整 YAML 的 payload 条目计数；YAML/MRS 以及 domain/ipcidr 子集不重复累计。NAME 链接指向完整 YAML，FILES 标明各文件的 behavior 与子集数量。

| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED | FILES |
| --- | --- | ---: | ---: | ---: | --- |
| [Bahamut](Bahamut.yaml) | 任务 bahamut；domain | 5 | 0 | 0 | [YAML domain](Bahamut.yaml) / [MRS domain](Bahamut.mrs) |
| [Biliintl](Biliintl.yaml) | 任务 biliintl；domain | 12 | 0 | 0 | [YAML domain](Biliintl.yaml) / [MRS domain](Biliintl.mrs) |
| [CloudIP/aliyun_non_china](CloudIP/aliyun_non_china.yaml) | 任务 cloudip-aliyun；ipcidr | 151 | — | 0 | [YAML ipcidr](CloudIP/aliyun_non_china.yaml) / [MRS ipcidr](CloudIP/aliyun_non_china.mrs) |
| [CloudIP/bytedance_non_china](CloudIP/bytedance_non_china.yaml) | 任务 cloudip-bytedance；ipcidr | 88 | — | 0 | [YAML ipcidr](CloudIP/bytedance_non_china.yaml) / [MRS ipcidr](CloudIP/bytedance_non_china.mrs) |
| [CloudIP/huawei_non_china](CloudIP/huawei_non_china.yaml) | 任务 cloudip-huawei；ipcidr | 48 | — | 0 | [YAML ipcidr](CloudIP/huawei_non_china.yaml) / [MRS ipcidr](CloudIP/huawei_non_china.mrs) |
| [CloudIP/tencent_non_china](CloudIP/tencent_non_china.yaml) | 任务 cloudip-tencent；ipcidr | 305 | — | 0 | [YAML ipcidr](CloudIP/tencent_non_china.yaml) / [MRS ipcidr](CloudIP/tencent_non_china.mrs) |
| [DirectSupplements](DirectSupplements.full.yaml) | 任务 directsupplements；classical；含子集，规则数按完整 YAML | 101 | 0 | 0 | [YAML classical 完整](DirectSupplements.full.yaml) / [YAML domain 子集 95](DirectSupplements.yaml) / [MRS domain 子集 95](DirectSupplements.mrs) |
| [ForceDirect](ForceDirect.yaml) | 任务 forcedirect；domain | 22 | 0 | 0 | [YAML domain](ForceDirect.yaml) / [MRS domain](ForceDirect.mrs) |
| [ProxyDownload](ProxyDownload.yaml) | 任务 proxydownload；domain | 24 | 0 | 0 | [YAML domain](ProxyDownload.yaml) / [MRS domain](ProxyDownload.mrs) |
| [ProxyForum](ProxyForum.yaml) | 任务 proxyforum；domain | 28 | 0 | 0 | [YAML domain](ProxyForum.yaml) / [MRS domain](ProxyForum.mrs) |
| [ProxyHK](ProxyHK.full.yaml) | 任务 proxyhk；classical；含子集，规则数按完整 YAML | 54 | 0 | 0 | [YAML classical 完整](ProxyHK.full.yaml) / [YAML domain 子集 53](ProxyHK.yaml) / [MRS domain 子集 53](ProxyHK.mrs) |
| [ProxyJP](ProxyJP.yaml) | 任务 proxyjp；domain | 17 | 0 | 0 | [YAML domain](ProxyJP.yaml) / [MRS domain](ProxyJP.mrs) |
| [ProxyMusic](ProxyMusic.yaml) | 任务 proxymusic；domain | 42 | 0 | 0 | [YAML domain](ProxyMusic.yaml) / [MRS domain](ProxyMusic.mrs) |
| [ProxyUS](ProxyUS.yaml) | 任务 proxyus；domain | 69 | 0 | 0 | [YAML domain](ProxyUS.yaml) / [MRS domain](ProxyUS.mrs) |
| [RejectDesktop](RejectDesktop.yaml) | 任务 reject-desktop；domain | 1,978 | 149,022 | 0 | [YAML domain](RejectDesktop.yaml) / [MRS domain](RejectDesktop.mrs) |
| [RejectIP/sukka_reject_ip_contain_china](RejectIP/sukka_reject_ip_contain_china.yaml) | 任务 rejectip；ipcidr | 147 | — | 0 | [YAML ipcidr](RejectIP/sukka_reject_ip_contain_china.yaml) / [MRS ipcidr](RejectIP/sukka_reject_ip_contain_china.mrs) |
| [RejectSupplements](RejectSupplements.yaml) | 任务 adavenue；classical；含子集，规则数按完整 YAML | 762 | 235 | 0 | [YAML classical 完整](RejectSupplements.yaml) / [YAML domain 子集 745](RejectSupplements.domain.yaml) / [MRS domain 子集 745](RejectSupplements.domain.mrs) / [YAML ipcidr 子集 13](RejectSupplements.ipcidr.yaml) / [MRS ipcidr 子集 13](RejectSupplements.ipcidr.mrs) |
| [cf_preferred](cf_preferred.yaml) | 任务 cf-preferred；domain | 9 | 0 | 0 | [YAML domain](cf_preferred.yaml) / [MRS domain](cf_preferred.mrs) |
| [lite/AI](lite/AI.yaml) | 任务 ai；domain | 58 | 3 | 1 | [YAML domain](lite/AI.yaml) / [MRS domain](lite/AI.mrs) |
| [lite/Amazon](lite/Amazon.full.yaml) | 任务 amazon；classical；含子集，规则数按完整 YAML | 118 | 35 | 1 | [YAML classical 完整](lite/Amazon.full.yaml) / [YAML domain 子集 117](lite/Amazon.yaml) / [MRS domain 子集 117](lite/Amazon.mrs) |
| [lite/Bilibili](lite/Bilibili.yaml) | 任务 bilibili；domain | 6 | 0 | 0 | [YAML domain](lite/Bilibili.yaml) / [MRS domain](lite/Bilibili.mrs) |
| [lite/CDN](lite/CDN.yaml) | 任务 cdn；domain | 358 | 4,346 | 0 | [YAML domain](lite/CDN.yaml) / [MRS domain](lite/CDN.mrs) |
| [lite/Cloudflare](lite/Cloudflare.yaml) | 任务 cloudflare；domain | 39 | 5 | 0 | [YAML domain](lite/Cloudflare.yaml) / [MRS domain](lite/Cloudflare.mrs) |
| [lite/Discord](lite/Discord.yaml) | 任务 discord；domain | 25 | 4 | 0 | [YAML domain](lite/Discord.yaml) / [MRS domain](lite/Discord.mrs) |
| [lite/Domestic](lite/Domestic.yaml) | 任务 domestic；domain | 868 | 11 | 0 | [YAML domain](lite/Domestic.yaml) / [MRS domain](lite/Domestic.mrs) |
| [lite/GitHub](lite/GitHub.yaml) | 任务 github；domain | 25 | 6 | 0 | [YAML domain](lite/GitHub.yaml) / [MRS domain](lite/GitHub.mrs) |
| [lite/Global](lite/Global.full.yaml) | 任务 global；classical；含子集，规则数按完整 YAML | 1,147 | 135 | 0 | [YAML classical 完整](lite/Global.full.yaml) / [YAML domain 子集 1,145](lite/Global.yaml) / [MRS domain 子集 1,145](lite/Global.mrs) |
| [lite/Google](lite/Google.full.yaml) | 任务 google；classical；含子集，规则数按完整 YAML | 314 | 127 | 0 | [YAML classical 完整](lite/Google.full.yaml) / [YAML domain 子集 313](lite/Google.yaml) / [MRS domain 子集 313](lite/Google.mrs) |
| [lite/Lan](lite/Lan.yaml) | 任务 lan；domain | 31 | 19 | 0 | [YAML domain](lite/Lan.yaml) / [MRS domain](lite/Lan.mrs) |
| [lite/Meta](lite/Meta.yaml) | 任务 facebook；domain | 43 | 522 | 0 | [YAML domain](lite/Meta.yaml) / [MRS domain](lite/Meta.mrs) |
| [lite/Microsoft](lite/Microsoft.yaml) | 任务 microsoft；domain | 87 | 4 | 0 | [YAML domain](lite/Microsoft.yaml) / [MRS domain](lite/Microsoft.mrs) |
| [lite/Reddit](lite/Reddit.yaml) | 任务 reddit；domain | 5 | 3 | 0 | [YAML domain](lite/Reddit.yaml) / [MRS domain](lite/Reddit.mrs) |
| [lite/Streaming](lite/Streaming.full.yaml) | 任务 streaming；classical；含子集，规则数按完整 YAML | 227 | 109 | 0 | [YAML classical 完整](lite/Streaming.full.yaml) / [YAML domain 子集 215](lite/Streaming.yaml) / [MRS domain 子集 215](lite/Streaming.mrs) |
| [lite/Twitter](lite/Twitter.yaml) | 任务 twitter；domain | 24 | 9 | 0 | [YAML domain](lite/Twitter.yaml) / [MRS domain](lite/Twitter.mrs) |
| [lite/YouTube](lite/YouTube.yaml) | 任务 youtube；domain | 15 | 29 | 0 | [YAML domain](lite/YouTube.yaml) / [MRS domain](lite/YouTube.mrs) |
| [lite/connectivity_check](lite/connectivity_check.yaml) | 任务 connectivity-check；domain | 20 | 8 | 0 | [YAML domain](lite/connectivity_check.yaml) / [MRS domain](lite/connectivity_check.mrs) |
| [lite/reject](lite/reject.yaml) | 任务 reject-white；domain | 81,035 | 69,965 | 0 | [YAML domain](lite/reject.yaml) / [MRS domain](lite/reject.mrs) |
| [rule-set/apple_cdn](rule-set/apple_cdn.yaml) | 任务 domainset-apple_cdn；domain | 159 | 1 | 0 | [YAML domain](rule-set/apple_cdn.yaml) / [MRS domain](rule-set/apple_cdn.mrs) |
| [rule-set/cdn](rule-set/cdn.yaml) | 任务 domainset-cdn；domain | 4,703 | 1 | 0 | [YAML domain](rule-set/cdn.yaml) / [MRS domain](rule-set/cdn.mrs) |
| [rule-set/download](rule-set/download.yaml) | 任务 domainset-download；domain | 1,970 | 1 | 0 | [YAML domain](rule-set/download.yaml) / [MRS domain](rule-set/download.mrs) |
| [sukka/domainset/apple_cdn](sukka/domainset/apple_cdn.yaml) | Sukka 上游转换；domain | 159 | 1 | 0 | [YAML domain](sukka/domainset/apple_cdn.yaml) / [MRS domain](sukka/domainset/apple_cdn.mrs) / [原始 TXT](sukka/domainset/apple_cdn.txt) |
| [sukka/domainset/cdn](sukka/domainset/cdn.yaml) | Sukka 上游转换；domain | 4,703 | 1 | 0 | [YAML domain](sukka/domainset/cdn.yaml) / [MRS domain](sukka/domainset/cdn.mrs) / [原始 TXT](sukka/domainset/cdn.txt) |
| [sukka/domainset/clash_fake_ip_filter](sukka/domainset/clash_fake_ip_filter.yaml) | Sukka 上游转换；domain | 26 | 1 | 0 | [YAML domain](sukka/domainset/clash_fake_ip_filter.yaml) / [MRS domain](sukka/domainset/clash_fake_ip_filter.mrs) / [原始 TXT](sukka/domainset/clash_fake_ip_filter.txt) |
| [sukka/domainset/download](sukka/domainset/download.yaml) | Sukka 上游转换；domain | 1,970 | 1 | 0 | [YAML domain](sukka/domainset/download.yaml) / [MRS domain](sukka/domainset/download.mrs) / [原始 TXT](sukka/domainset/download.txt) |
| [sukka/domainset/game-download](sukka/domainset/game-download.yaml) | Sukka 上游转换；domain | 52 | 1 | 0 | [YAML domain](sukka/domainset/game-download.yaml) / [MRS domain](sukka/domainset/game-download.mrs) / [原始 TXT](sukka/domainset/game-download.txt) |
| [sukka/domainset/icloud_private_relay](sukka/domainset/icloud_private_relay.yaml) | Sukka 上游转换；domain | 6 | 1 | 0 | [YAML domain](sukka/domainset/icloud_private_relay.yaml) / [MRS domain](sukka/domainset/icloud_private_relay.mrs) / [原始 TXT](sukka/domainset/icloud_private_relay.txt) |
| [sukka/domainset/reject](sukka/domainset/reject.yaml) | Sukka 上游转换；domain | 150,999 | 1 | 0 | [YAML domain](sukka/domainset/reject.yaml) / [MRS domain](sukka/domainset/reject.mrs) / [原始 TXT](sukka/domainset/reject.txt) |
| [sukka/domainset/reject_extra](sukka/domainset/reject_extra.yaml) | Sukka 上游转换；domain | 361,176 | 1 | 0 | [YAML domain](sukka/domainset/reject_extra.yaml) / [MRS domain](sukka/domainset/reject_extra.mrs) / [原始 TXT](sukka/domainset/reject_extra.txt) |
| [sukka/domainset/reject_phishing](sukka/domainset/reject_phishing.yaml) | Sukka 上游转换；domain | 127,143 | 1 | 0 | [YAML domain](sukka/domainset/reject_phishing.yaml) / [MRS domain](sukka/domainset/reject_phishing.mrs) / [原始 TXT](sukka/domainset/reject_phishing.txt) |
| [sukka/domainset/reject_sukka](sukka/domainset/reject_sukka.yaml) | Sukka 上游转换；classical | 0 | 0 | 0 | [YAML classical](sukka/domainset/reject_sukka.yaml) / [原始 TXT](sukka/domainset/reject_sukka.txt) |
| [sukka/domainset/speedtest](sukka/domainset/speedtest.yaml) | Sukka 上游转换；domain | 3,528 | 6 | 0 | [YAML domain](sukka/domainset/speedtest.yaml) / [MRS domain](sukka/domainset/speedtest.mrs) / [原始 TXT](sukka/domainset/speedtest.txt) |
| [sukka/ip/ai](sukka/ip/ai.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 844 | 1 | 0 | [YAML classical 完整](sukka/ip/ai.full.yaml) / [YAML ipcidr 子集 843](sukka/ip/ai.yaml) / [MRS ipcidr 子集 843](sukka/ip/ai.mrs) / [原始 TXT](sukka/ip/ai.txt) |
| [sukka/ip/apple_services](sukka/ip/apple_services.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 10 | 1 | 0 | [YAML classical 完整](sukka/ip/apple_services.full.yaml) / [YAML ipcidr 子集 10](sukka/ip/apple_services.yaml) / [MRS ipcidr 子集 10](sukka/ip/apple_services.mrs) / [原始 TXT](sukka/ip/apple_services.txt) |
| [sukka/ip/cdn](sukka/ip/cdn.yaml) | Sukka 上游转换；ipcidr | 3 | 1 | 0 | [YAML ipcidr](sukka/ip/cdn.yaml) / [MRS ipcidr](sukka/ip/cdn.mrs) / [原始 TXT](sukka/ip/cdn.txt) |
| [sukka/ip/china_ip](sukka/ip/china_ip.yaml) | Sukka 上游转换；ipcidr | 3,878 | 0 | 0 | [YAML ipcidr](sukka/ip/china_ip.yaml) / [MRS ipcidr](sukka/ip/china_ip.mrs) / [原始 TXT](sukka/ip/china_ip.txt) |
| [sukka/ip/china_ip_ipv6](sukka/ip/china_ip_ipv6.yaml) | Sukka 上游转换；ipcidr | 1,288 | 0 | 0 | [YAML ipcidr](sukka/ip/china_ip_ipv6.yaml) / [MRS ipcidr](sukka/ip/china_ip_ipv6.mrs) / [原始 TXT](sukka/ip/china_ip_ipv6.txt) |
| [sukka/ip/domestic](sukka/ip/domestic.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 2 | 1 | 0 | [YAML classical 完整](sukka/ip/domestic.full.yaml) / [YAML ipcidr 子集 2](sukka/ip/domestic.yaml) / [MRS ipcidr 子集 2](sukka/ip/domestic.mrs) / [原始 TXT](sukka/ip/domestic.txt) |
| [sukka/ip/download](sukka/ip/download.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 11 | 1 | 0 | [YAML classical 完整](sukka/ip/download.full.yaml) / [YAML ipcidr 子集 11](sukka/ip/download.yaml) / [MRS ipcidr 子集 11](sukka/ip/download.mrs) / [原始 TXT](sukka/ip/download.txt) |
| [sukka/ip/lan](sukka/ip/lan.yaml) | Sukka 上游转换；ipcidr | 11 | 1 | 0 | [YAML ipcidr](sukka/ip/lan.yaml) / [MRS ipcidr](sukka/ip/lan.mrs) / [原始 TXT](sukka/ip/lan.txt) |
| [sukka/ip/neteasemusic](sukka/ip/neteasemusic.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 17 | 1 | 0 | [YAML classical 完整](sukka/ip/neteasemusic.full.yaml) / [YAML ipcidr 子集 17](sukka/ip/neteasemusic.yaml) / [MRS ipcidr 子集 17](sukka/ip/neteasemusic.mrs) / [原始 TXT](sukka/ip/neteasemusic.txt) |
| [sukka/ip/reject](sukka/ip/reject.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 781 | 1 | 0 | [YAML classical 完整](sukka/ip/reject.full.yaml) / [YAML ipcidr 子集 766](sukka/ip/reject.yaml) / [MRS ipcidr 子集 766](sukka/ip/reject.mrs) / [原始 TXT](sukka/ip/reject.txt) |
| [sukka/ip/stream](sukka/ip/stream.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 19 | 1 | 0 | [YAML classical 完整](sukka/ip/stream.full.yaml) / [YAML ipcidr 子集 19](sukka/ip/stream.yaml) / [MRS ipcidr 子集 19](sukka/ip/stream.mrs) / [原始 TXT](sukka/ip/stream.txt) |
| [sukka/ip/stream_biliintl](sukka/ip/stream_biliintl.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_biliintl.yaml) / [原始 TXT](sukka/ip/stream_biliintl.txt) |
| [sukka/ip/stream_eu](sukka/ip/stream_eu.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_eu.yaml) / [原始 TXT](sukka/ip/stream_eu.txt) |
| [sukka/ip/stream_hk](sukka/ip/stream_hk.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_hk.yaml) / [原始 TXT](sukka/ip/stream_hk.txt) |
| [sukka/ip/stream_jp](sukka/ip/stream_jp.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_jp.yaml) / [原始 TXT](sukka/ip/stream_jp.txt) |
| [sukka/ip/stream_kr](sukka/ip/stream_kr.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_kr.yaml) / [原始 TXT](sukka/ip/stream_kr.txt) |
| [sukka/ip/stream_tw](sukka/ip/stream_tw.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_tw.yaml) / [原始 TXT](sukka/ip/stream_tw.txt) |
| [sukka/ip/stream_us](sukka/ip/stream_us.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/ip/stream_us.yaml) / [原始 TXT](sukka/ip/stream_us.txt) |
| [sukka/ip/telegram](sukka/ip/telegram.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 14 | 1 | 0 | [YAML classical 完整](sukka/ip/telegram.full.yaml) / [YAML ipcidr 子集 14](sukka/ip/telegram.yaml) / [MRS ipcidr 子集 14](sukka/ip/telegram.mrs) / [原始 TXT](sukka/ip/telegram.txt) |
| [sukka/ip/telegram_asn](sukka/ip/telegram_asn.yaml) | Sukka 上游转换；classical | 5 | 1 | 0 | [YAML classical](sukka/ip/telegram_asn.yaml) / [原始 TXT](sukka/ip/telegram_asn.txt) |
| [sukka/ip/teleproto](sukka/ip/teleproto.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 14 | 1 | 0 | [YAML classical 完整](sukka/ip/teleproto.full.yaml) / [YAML ipcidr 子集 14](sukka/ip/teleproto.yaml) / [MRS ipcidr 子集 14](sukka/ip/teleproto.mrs) / [原始 TXT](sukka/ip/teleproto.txt) |
| [sukka/non_ip/ai](sukka/non_ip/ai.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 59 | 1 | 0 | [YAML classical 完整](sukka/non_ip/ai.full.yaml) / [YAML domain 子集 57](sukka/non_ip/ai.yaml) / [MRS domain 子集 57](sukka/non_ip/ai.mrs) / [原始 TXT](sukka/non_ip/ai.txt) |
| [sukka/non_ip/apple_cdn](sukka/non_ip/apple_cdn.yaml) | Sukka 上游转换；classical | 0 | 0 | 0 | [YAML classical](sukka/non_ip/apple_cdn.yaml) / [原始 TXT](sukka/non_ip/apple_cdn.txt) |
| [sukka/non_ip/apple_cn](sukka/non_ip/apple_cn.yaml) | Sukka 上游转换；domain | 9 | 1 | 0 | [YAML domain](sukka/non_ip/apple_cn.yaml) / [MRS domain](sukka/non_ip/apple_cn.mrs) / [原始 TXT](sukka/non_ip/apple_cn.txt) |
| [sukka/non_ip/apple_intelligence](sukka/non_ip/apple_intelligence.yaml) | Sukka 上游转换；domain | 5 | 1 | 0 | [YAML domain](sukka/non_ip/apple_intelligence.yaml) / [MRS domain](sukka/non_ip/apple_intelligence.mrs) / [原始 TXT](sukka/non_ip/apple_intelligence.txt) |
| [sukka/non_ip/apple_services](sukka/non_ip/apple_services.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 25 | 1 | 0 | [YAML classical 完整](sukka/non_ip/apple_services.full.yaml) / [YAML ipcidr 子集 1](sukka/non_ip/apple_services.ipcidr.yaml) / [MRS ipcidr 子集 1](sukka/non_ip/apple_services.ipcidr.mrs) / [YAML domain 子集 16](sukka/non_ip/apple_services.yaml) / [MRS domain 子集 16](sukka/non_ip/apple_services.mrs) / [原始 TXT](sukka/non_ip/apple_services.txt) |
| [sukka/non_ip/cdn](sukka/non_ip/cdn.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 85 | 1 | 0 | [YAML classical 完整](sukka/non_ip/cdn.full.yaml) / [YAML domain 子集 65](sukka/non_ip/cdn.yaml) / [MRS domain 子集 65](sukka/non_ip/cdn.mrs) / [原始 TXT](sukka/non_ip/cdn.txt) |
| [sukka/non_ip/cloudmounter](sukka/non_ip/cloudmounter.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/non_ip/cloudmounter.yaml) / [原始 TXT](sukka/non_ip/cloudmounter.txt) |
| [sukka/non_ip/direct](sukka/non_ip/direct.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 218 | 1 | 0 | [YAML classical 完整](sukka/non_ip/direct.full.yaml) / [YAML domain 子集 173](sukka/non_ip/direct.yaml) / [MRS domain 子集 173](sukka/non_ip/direct.mrs) / [原始 TXT](sukka/non_ip/direct.txt) |
| [sukka/non_ip/domestic](sukka/non_ip/domestic.yaml) | Sukka 上游转换；domain | 875 | 1 | 0 | [YAML domain](sukka/non_ip/domestic.yaml) / [MRS domain](sukka/non_ip/domestic.mrs) / [原始 TXT](sukka/non_ip/domestic.txt) |
| [sukka/non_ip/domestic_cdn](sukka/non_ip/domestic_cdn.yaml) | Sukka 上游转换；domain | 46 | 1 | 0 | [YAML domain](sukka/non_ip/domestic_cdn.yaml) / [MRS domain](sukka/non_ip/domestic_cdn.mrs) / [原始 TXT](sukka/non_ip/domestic_cdn.txt) |
| [sukka/non_ip/download](sukka/non_ip/download.yaml) | Sukka 上游转换；domain | 9 | 1 | 0 | [YAML domain](sukka/non_ip/download.yaml) / [MRS domain](sukka/non_ip/download.mrs) / [原始 TXT](sukka/non_ip/download.txt) |
| [sukka/non_ip/gitlab](sukka/non_ip/gitlab.yaml) | Sukka 上游转换；domain | 1 | 1 | 0 | [YAML domain](sukka/non_ip/gitlab.yaml) / [MRS domain](sukka/non_ip/gitlab.mrs) / [原始 TXT](sukka/non_ip/gitlab.txt) |
| [sukka/non_ip/global](sukka/non_ip/global.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 1,277 | 1 | 0 | [YAML classical 完整](sukka/non_ip/global.full.yaml) / [YAML domain 子集 1,268](sukka/non_ip/global.yaml) / [MRS domain 子集 1,268](sukka/non_ip/global.mrs) / [原始 TXT](sukka/non_ip/global.txt) |
| [sukka/non_ip/global_plus](sukka/non_ip/global_plus.yaml) | Sukka 上游转换；classical | 0 | 0 | 0 | [YAML classical](sukka/non_ip/global_plus.yaml) / [原始 TXT](sukka/non_ip/global_plus.txt) |
| [sukka/non_ip/lan](sukka/non_ip/lan.yaml) | Sukka 上游转换；domain | 49 | 1 | 0 | [YAML domain](sukka/non_ip/lan.yaml) / [MRS domain](sukka/non_ip/lan.mrs) / [原始 TXT](sukka/non_ip/lan.txt) |
| [sukka/non_ip/microsoft](sukka/non_ip/microsoft.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 83 | 1 | 0 | [YAML classical 完整](sukka/non_ip/microsoft.full.yaml) / [YAML domain 子集 80](sukka/non_ip/microsoft.yaml) / [MRS domain 子集 80](sukka/non_ip/microsoft.mrs) / [原始 TXT](sukka/non_ip/microsoft.txt) |
| [sukka/non_ip/microsoft_cdn](sukka/non_ip/microsoft_cdn.yaml) | Sukka 上游转换；domain | 50 | 1 | 0 | [YAML domain](sukka/non_ip/microsoft_cdn.yaml) / [MRS domain](sukka/non_ip/microsoft_cdn.mrs) / [原始 TXT](sukka/non_ip/microsoft_cdn.txt) |
| [sukka/non_ip/my_direct](sukka/non_ip/my_direct.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 2 | 1 | 0 | [YAML classical 完整](sukka/non_ip/my_direct.full.yaml) / [YAML domain 子集 1](sukka/non_ip/my_direct.yaml) / [MRS domain 子集 1](sukka/non_ip/my_direct.mrs) / [原始 TXT](sukka/non_ip/my_direct.txt) |
| [sukka/non_ip/my_git](sukka/non_ip/my_git.yaml) | Sukka 上游转换；domain | 7 | 1 | 0 | [YAML domain](sukka/non_ip/my_git.yaml) / [MRS domain](sukka/non_ip/my_git.mrs) / [原始 TXT](sukka/non_ip/my_git.txt) |
| [sukka/non_ip/my_plus](sukka/non_ip/my_plus.yaml) | Sukka 上游转换；domain | 15 | 1 | 0 | [YAML domain](sukka/non_ip/my_plus.yaml) / [MRS domain](sukka/non_ip/my_plus.mrs) / [原始 TXT](sukka/non_ip/my_plus.txt) |
| [sukka/non_ip/my_proxy](sukka/non_ip/my_proxy.yaml) | Sukka 上游转换；domain | 16 | 1 | 0 | [YAML domain](sukka/non_ip/my_proxy.yaml) / [MRS domain](sukka/non_ip/my_proxy.mrs) / [原始 TXT](sukka/non_ip/my_proxy.txt) |
| [sukka/non_ip/my_reject](sukka/non_ip/my_reject.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 54 | 1 | 0 | [YAML classical 完整](sukka/non_ip/my_reject.full.yaml) / [YAML domain 子集 44](sukka/non_ip/my_reject.yaml) / [MRS domain 子集 44](sukka/non_ip/my_reject.mrs) / [原始 TXT](sukka/non_ip/my_reject.txt) |
| [sukka/non_ip/my_tw](sukka/non_ip/my_tw.yaml) | Sukka 上游转换；domain | 12 | 1 | 0 | [YAML domain](sukka/non_ip/my_tw.yaml) / [MRS domain](sukka/non_ip/my_tw.mrs) / [原始 TXT](sukka/non_ip/my_tw.txt) |
| [sukka/non_ip/my_us](sukka/non_ip/my_us.yaml) | Sukka 上游转换；domain | 6 | 1 | 0 | [YAML domain](sukka/non_ip/my_us.yaml) / [MRS domain](sukka/non_ip/my_us.mrs) / [原始 TXT](sukka/non_ip/my_us.txt) |
| [sukka/non_ip/neteasemusic](sukka/non_ip/neteasemusic.yaml) | Sukka 上游转换；domain | 2 | 1 | 0 | [YAML domain](sukka/non_ip/neteasemusic.yaml) / [MRS domain](sukka/non_ip/neteasemusic.mrs) / [原始 TXT](sukka/non_ip/neteasemusic.txt) |
| [sukka/non_ip/reject](sukka/non_ip/reject.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 366 | 2 | 0 | [YAML classical 完整](sukka/non_ip/reject.full.yaml) / [YAML ipcidr 子集 51](sukka/non_ip/reject.ipcidr.yaml) / [MRS ipcidr 子集 51](sukka/non_ip/reject.ipcidr.mrs) / [YAML domain 子集 172](sukka/non_ip/reject.yaml) / [MRS domain 子集 172](sukka/non_ip/reject.mrs) / [原始 TXT](sukka/non_ip/reject.txt) |
| [sukka/non_ip/reject-drop](sukka/non_ip/reject-drop.yaml) | Sukka 上游转换；domain | 30 | 1 | 0 | [YAML domain](sukka/non_ip/reject-drop.yaml) / [MRS domain](sukka/non_ip/reject-drop.mrs) / [原始 TXT](sukka/non_ip/reject-drop.txt) |
| [sukka/non_ip/reject-no-drop](sukka/non_ip/reject-no-drop.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 50 | 1 | 0 | [YAML classical 完整](sukka/non_ip/reject-no-drop.full.yaml) / [YAML domain 子集 48](sukka/non_ip/reject-no-drop.yaml) / [MRS domain 子集 48](sukka/non_ip/reject-no-drop.mrs) / [原始 TXT](sukka/non_ip/reject-no-drop.txt) |
| [sukka/non_ip/reject-url-regex](sukka/non_ip/reject-url-regex.yaml) | Sukka 上游转换；classical | 0 | 1 | 0 | [YAML classical](sukka/non_ip/reject-url-regex.yaml) / [原始 TXT](sukka/non_ip/reject-url-regex.txt) |
| [sukka/non_ip/sogouinput](sukka/non_ip/sogouinput.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 12 | 1 | 0 | [YAML classical 完整](sukka/non_ip/sogouinput.full.yaml) / [YAML domain 子集 9](sukka/non_ip/sogouinput.yaml) / [MRS domain 子集 9](sukka/non_ip/sogouinput.mrs) / [原始 TXT](sukka/non_ip/sogouinput.txt) |
| [sukka/non_ip/stream](sukka/non_ip/stream.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 286 | 1 | 0 | [YAML classical 完整](sukka/non_ip/stream.full.yaml) / [YAML domain 子集 258](sukka/non_ip/stream.yaml) / [MRS domain 子集 258](sukka/non_ip/stream.mrs) / [原始 TXT](sukka/non_ip/stream.txt) |
| [sukka/non_ip/stream_biliintl](sukka/non_ip/stream_biliintl.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 6 | 1 | 0 | [YAML classical 完整](sukka/non_ip/stream_biliintl.full.yaml) / [YAML domain 子集 5](sukka/non_ip/stream_biliintl.yaml) / [MRS domain 子集 5](sukka/non_ip/stream_biliintl.mrs) / [原始 TXT](sukka/non_ip/stream_biliintl.txt) |
| [sukka/non_ip/stream_eu](sukka/non_ip/stream_eu.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 8 | 1 | 0 | [YAML classical 完整](sukka/non_ip/stream_eu.full.yaml) / [YAML domain 子集 6](sukka/non_ip/stream_eu.yaml) / [MRS domain 子集 6](sukka/non_ip/stream_eu.mrs) / [原始 TXT](sukka/non_ip/stream_eu.txt) |
| [sukka/non_ip/stream_hk](sukka/non_ip/stream_hk.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 34 | 1 | 0 | [YAML classical 完整](sukka/non_ip/stream_hk.full.yaml) / [YAML domain 子集 27](sukka/non_ip/stream_hk.yaml) / [MRS domain 子集 27](sukka/non_ip/stream_hk.mrs) / [原始 TXT](sukka/non_ip/stream_hk.txt) |
| [sukka/non_ip/stream_jp](sukka/non_ip/stream_jp.yaml) | Sukka 上游转换；domain | 25 | 1 | 0 | [YAML domain](sukka/non_ip/stream_jp.yaml) / [MRS domain](sukka/non_ip/stream_jp.mrs) / [原始 TXT](sukka/non_ip/stream_jp.txt) |
| [sukka/non_ip/stream_kr](sukka/non_ip/stream_kr.yaml) | Sukka 上游转换；domain | 2 | 1 | 0 | [YAML domain](sukka/non_ip/stream_kr.yaml) / [MRS domain](sukka/non_ip/stream_kr.mrs) / [原始 TXT](sukka/non_ip/stream_kr.txt) |
| [sukka/non_ip/stream_tw](sukka/non_ip/stream_tw.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 34 | 1 | 0 | [YAML classical 完整](sukka/non_ip/stream_tw.full.yaml) / [YAML domain 子集 33](sukka/non_ip/stream_tw.yaml) / [MRS domain 子集 33](sukka/non_ip/stream_tw.mrs) / [原始 TXT](sukka/non_ip/stream_tw.txt) |
| [sukka/non_ip/stream_us](sukka/non_ip/stream_us.full.yaml) | Sukka 上游转换；classical；含子集，规则数按完整 YAML | 43 | 1 | 0 | [YAML classical 完整](sukka/non_ip/stream_us.full.yaml) / [YAML domain 子集 42](sukka/non_ip/stream_us.yaml) / [MRS domain 子集 42](sukka/non_ip/stream_us.mrs) / [原始 TXT](sukka/non_ip/stream_us.txt) |
| [sukka/non_ip/telegram](sukka/non_ip/telegram.yaml) | Sukka 上游转换；domain | 14 | 1 | 0 | [YAML domain](sukka/non_ip/telegram.yaml) / [MRS domain](sukka/non_ip/telegram.mrs) / [原始 TXT](sukka/non_ip/telegram.txt) |

# Routing Rule Sets

通用规则构建的统计入口，与各客户端 catalog 使用统一表格。

仅统计本轮构建实际生成的内容；local 或 --jobs 预览不代表完整仓库。

| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED |
| --- | --- | ---: | ---: | ---: |
| [mihomo](mihomo/catalog.md) | 108 个规则集，按规则计数 | 754,391 | ≥ 225,573 | 2 |
| [sing-box](sing-box/catalog.md) | 108 个规则集，按匹配值计数 | 755,453 | ≥ 226,043 | 2 |

## 文本规则

共 61 个文本规则文件，100,310 条规则，主动剔除 ≥ 226,925 条。

同一内容的不同客户端版本、依赖中间文件会分别列出，数量不代表全局去重后的规则数。原始上游快照不计入此表；REMOVED 仅统计当前任务的主动筛选，不含去重、覆盖合并及依赖任务筛选，文本 SKIPPED 为 —。

CIDR 集合运算无法按网段条数计算剔除数量，REMOVED 显示 —；汇总 ≥ 仅累计已知项。详细统计见 build-report.json。

| NAME | DESCRIPTION | RULES | REMOVED | SKIPPED | FILES |
| --- | --- | ---: | ---: | ---: | --- |
| [CloudIP/aliyun_non_china.txt](CloudIP/aliyun_non_china.txt) | 任务 cloudip-aliyun | 150 | — | — | [TXT](CloudIP/aliyun_non_china.txt) |
| [CloudIP/aliyun_non_china_ipv6.txt](CloudIP/aliyun_non_china_ipv6.txt) | 任务 cloudip-aliyun | 0 | — | — | [TXT](CloudIP/aliyun_non_china_ipv6.txt) |
| [CloudIP/bytedance_non_china.txt](CloudIP/bytedance_non_china.txt) | 任务 cloudip-bytedance | 91 | — | — | [TXT](CloudIP/bytedance_non_china.txt) |
| [CloudIP/bytedance_non_china_ipv6.txt](CloudIP/bytedance_non_china_ipv6.txt) | 任务 cloudip-bytedance | 0 | — | — | [TXT](CloudIP/bytedance_non_china_ipv6.txt) |
| [CloudIP/huawei_non_china.txt](CloudIP/huawei_non_china.txt) | 任务 cloudip-huawei | 46 | — | — | [TXT](CloudIP/huawei_non_china.txt) |
| [CloudIP/huawei_non_china_ipv6.txt](CloudIP/huawei_non_china_ipv6.txt) | 任务 cloudip-huawei | 0 | — | — | [TXT](CloudIP/huawei_non_china_ipv6.txt) |
| [CloudIP/tencent_non_china.txt](CloudIP/tencent_non_china.txt) | 任务 cloudip-tencent | 305 | — | — | [TXT](CloudIP/tencent_non_china.txt) |
| [CloudIP/tencent_non_china_ipv6.txt](CloudIP/tencent_non_china_ipv6.txt) | 任务 cloudip-tencent | 0 | — | — | [TXT](CloudIP/tencent_non_china_ipv6.txt) |
| [RejectDesktop.list](RejectDesktop.list) | 任务 reject-desktop | 1,980 | 149,592 | — | [LIST](RejectDesktop.list) |
| [RejectIP/sukka_reject_ip_contain_china.txt](RejectIP/sukka_reject_ip_contain_china.txt) | 任务 rejectip | 147 | — | — | [TXT](RejectIP/sukka_reject_ip_contain_china.txt) |
| [RejectIP/sukka_reject_ip_contain_china_ipv6.txt](RejectIP/sukka_reject_ip_contain_china_ipv6.txt) | 任务 rejectip | 0 | — | — | [TXT](RejectIP/sukka_reject_ip_contain_china_ipv6.txt) |
| [RejectSupplements.list](RejectSupplements.list) | 任务 adavenue | 762 | 235 | — | [LIST](RejectSupplements.list) |
| [domainset/Apple_CDN.list](domainset/Apple_CDN.list) | 任务 domainset-apple-cdn | 159 | 1 | — | [LIST](domainset/Apple_CDN.list) |
| [domainset/CDN.list](domainset/CDN.list) | 任务 domainset-cdn | 4,703 | 1 | — | [LIST](domainset/CDN.list) |
| [domainset/Download.list](domainset/Download.list) | 任务 domainset-download | 1,971 | 1 | — | [LIST](domainset/Download.list) |
| [ip/Telegram_IP.list](ip/Telegram_IP.list) | 任务 telegram-ip | 14 | 1 | — | [LIST](ip/Telegram_IP.list) |
| [lite/AI.list](lite/AI.list) | 任务 ai | 59 | 3 | — | [LIST](lite/AI.list) |
| [lite/Amazon.list](lite/Amazon.list) | 任务 amazon | 119 | 35 | — | [LIST](lite/Amazon.list) |
| [lite/CDN.list](lite/CDN.list) | 任务 cdn | 358 | 4,346 | — | [LIST](lite/CDN.list) |
| [lite/Cloudflare.list](lite/Cloudflare.list) | 任务 cloudflare | 39 | 5 | — | [LIST](lite/Cloudflare.list) |
| [lite/Discord.list](lite/Discord.list) | 任务 discord | 25 | 4 | — | [LIST](lite/Discord.list) |
| [lite/Domestic.list](lite/Domestic.list) | 任务 domestic | 868 | 11 | — | [LIST](lite/Domestic.list) |
| [lite/GitHub.list](lite/GitHub.list) | 任务 github | 25 | 6 | — | [LIST](lite/GitHub.list) |
| [lite/Global.list](lite/Global.list) | 任务 global | 1,147 | 135 | — | [LIST](lite/Global.list) |
| [lite/Google.list](lite/Google.list) | 任务 google | 314 | 127 | — | [LIST](lite/Google.list) |
| [lite/Lan.list](lite/Lan.list) | 任务 lan | 31 | 19 | — | [LIST](lite/Lan.list) |
| [lite/Meta.list](lite/Meta.list) | 任务 facebook | 43 | 522 | — | [LIST](lite/Meta.list) |
| [lite/Microsoft.list](lite/Microsoft.list) | 任务 microsoft | 87 | 4 | — | [LIST](lite/Microsoft.list) |
| [lite/Reddit.list](lite/Reddit.list) | 任务 reddit | 5 | 3 | — | [LIST](lite/Reddit.list) |
| [lite/Streaming.list](lite/Streaming.list) | 任务 streaming | 230 | 109 | — | [LIST](lite/Streaming.list) |
| [lite/Twitter.list](lite/Twitter.list) | 任务 twitter | 24 | 9 | — | [LIST](lite/Twitter.list) |
| [lite/YouTube.list](lite/YouTube.list) | 任务 youtube | 15 | 29 | — | [LIST](lite/YouTube.list) |
| [lite/connectivity_check.list](lite/connectivity_check.list) | 任务 connectivity-check | 20 | 8 | — | [LIST](lite/connectivity_check.list) |
| [lite/reject.list](lite/reject.list) | 任务 reject-white | 81,273 | 70,299 | — | [LIST](lite/reject.list) |
| [loon/Amazon.list](loon/Amazon.list) | 任务 regional-loon-amazon | 167 | 38 | — | [LIST](loon/Amazon.list) |
| [loon/Cloudflare.list](loon/Cloudflare.list) | 任务 regional-loon-cloudflare | 65 | 0 | — | [LIST](loon/Cloudflare.list) |
| [loon/Facebook.list](loon/Facebook.list) | 任务 regional-loon-facebook | 563 | 7 | — | [LIST](loon/Facebook.list) |
| [loon/Google.list](loon/Google.list) | 任务 regional-loon-google | 441 | 257 | — | [LIST](loon/Google.list) |
| [loon/YouTube.list](loon/YouTube.list) | 任务 regional-loon-youtube | 44 | 146 | — | [LIST](loon/YouTube.list) |
| [mihomo/Amazon.list](mihomo/Amazon.list) | 任务 regional-mihomo-amazon | 165 | 38 | — | [LIST](mihomo/Amazon.list) |
| [mihomo/Cloudflare.list](mihomo/Cloudflare.list) | 任务 regional-mihomo-cloudflare | 65 | 0 | — | [LIST](mihomo/Cloudflare.list) |
| [mihomo/Facebook.list](mihomo/Facebook.list) | 任务 regional-mihomo-facebook | 563 | 7 | — | [LIST](mihomo/Facebook.list) |
| [mihomo/Google.list](mihomo/Google.list) | 任务 regional-mihomo-google | 444 | 257 | — | [LIST](mihomo/Google.list) |
| [mihomo/YouTube.list](mihomo/YouTube.list) | 任务 regional-mihomo-youtube | 37 | 146 | — | [LIST](mihomo/YouTube.list) |
| [non_ip/Amazon.list](non_ip/Amazon.list) | 任务 non-ip-amazon | 153 | 15 | — | [LIST](non_ip/Amazon.list) |
| [non_ip/Apple_CN.list](non_ip/Apple_CN.list) | 任务 apple-cn | 9 | 1 | — | [LIST](non_ip/Apple_CN.list) |
| [non_ip/Apple_Services.list](non_ip/Apple_Services.list) | 任务 apple-services | 25 | 1 | — | [LIST](non_ip/Apple_Services.list) |
| [non_ip/CDN.list](non_ip/CDN.list) | 任务 non-ip-cdn | 85 | 1 | — | [LIST](non_ip/CDN.list) |
| [non_ip/Cloudflare.list](non_ip/Cloudflare.list) | 任务 non-ip-cloudflare | 43 | 22 | — | [LIST](non_ip/Cloudflare.list) |
| [non_ip/Download.list](non_ip/Download.list) | 任务 non-ip-download | 10 | 1 | — | [LIST](non_ip/Download.list) |
| [non_ip/Facebook.list](non_ip/Facebook.list) | 任务 non-ip-facebook | 539 | 24 | — | [LIST](non_ip/Facebook.list) |
| [non_ip/Google.list](non_ip/Google.list) | 任务 non-ip-google | 441 | 5 | — | [LIST](non_ip/Google.list) |
| [non_ip/Microsoft_CDN.list](non_ip/Microsoft_CDN.list) | 任务 microsoft-cdn | 49 | 1 | — | [LIST](non_ip/Microsoft_CDN.list) |
| [non_ip/PCDN_reject_no_drop.list](non_ip/PCDN_reject_no_drop.list) | 任务 pcdn-reject-no-drop | 51 | 1 | — | [LIST](non_ip/PCDN_reject_no_drop.list) |
| [non_ip/Telegram_Non_IP.list](non_ip/Telegram_Non_IP.list) | 任务 telegram-non-ip | 14 | 1 | — | [LIST](non_ip/Telegram_Non_IP.list) |
| [non_ip/YouTube.list](non_ip/YouTube.list) | 任务 non-ip-youtube | 41 | 3 | — | [LIST](non_ip/YouTube.list) |
| [surge/Amazon.list](surge/Amazon.list) | 任务 regional-surge-amazon | 168 | 38 | — | [LIST](surge/Amazon.list) |
| [surge/Cloudflare.list](surge/Cloudflare.list) | 任务 regional-surge-cloudflare | 65 | 0 | — | [LIST](surge/Cloudflare.list) |
| [surge/Facebook.list](surge/Facebook.list) | 任务 regional-surge-facebook | 563 | 7 | — | [LIST](surge/Facebook.list) |
| [surge/Google.list](surge/Google.list) | 任务 regional-surge-google | 446 | 257 | — | [LIST](surge/Google.list) |
| [surge/YouTube.list](surge/YouTube.list) | 任务 regional-surge-youtube | 44 | 146 | — | [LIST](surge/YouTube.list) |

## 独立构建

- [Anywhere catalog](Anywhere/catalog.md)：由 Anywhere 工作流维护。
- [GeoIP 统计](GeoIP/README.md)：保持原有生成与展示形式。

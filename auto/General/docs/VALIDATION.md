> 此页记录上一轮公共引擎重构。后续单文件 YAML 配置迁移的结果与上线状态另见 [YAML_MIGRATION](YAML_MIGRATION.md)。

# 本次完善的验证记录

验证日期：2026-12-04。下文记录上线前的本地对照验证；随后本版本已完成 GitHub 正式构建、发布及分支清理，实际提交和运行记录见 [DEPLOYMENT.md](../DEPLOYMENT.md)。

## 环境和基线

Windows amd64，Python 3.14.10、Node.js 26.14.0。真实二进制编译使用本机已有 mihomo v1.19.34 与 sing-box 1.14.7；没有为这次离线对照重新查询最新版本。正式工作流仍每轮动态解析最新正式版，并使用 Python 3.11、Node.js 22。

从 Git HEAD 提取改写前的活动实现到隔离目录，与新实现使用完全相同的本地来源缓存、上游检出、当前业务配置和编译器。不会把联网时上游不同批次的变化误认为代码差异。

## 结果

| 验证 | 结果 |
| --- | --- |
| Python 回归 | 63 项通过 |
| Node.js CIDR 回归 | 3 项通过 |
| 场景和文件筛选示例 | 全部通过，包括 README 的精确删除、覆盖提取、添加、按规则覆盖保留/删除、按类型删除 |
| 参数表与字段定义一致性 | 通过 |
| actionlint | Rules v2、Rules documentation 及原 Anywhere 工作流通过 |
| 归档独立性 | 不复制旧脚本/旧依赖的临时目录，plan 与 local 构建通过，生成 70 个文件 |
| 历史文件核对 | 36 个归档文件与原 Git 内容一致，文本换行规范化后核对 SHA-256 |
| 完整构建 | 48 个任务、611 个文件；213 个文件标记已编译，含兼容别名 |
| 与改写前逐字节比较 | same=611，changed=0，new=0，missing=0 |
| 第二轮构建逐字节比较 | same=611，changed=0，new=0，missing=0 |
| 最终重复项审计 | 检查 232 项过滤输出和转换记录；过滤 LIST 与生成 YAML 未发现重复项 |
| 实际完整包的临时发布 | 614 个待写文件（包含发布元数据和所有权清单），全部摘要核对通过 |
| 运行编号、上游提交号和解析时间变化后的第二次发布 | updated=0，deleted=0 |
| 未审核转换遗漏 | 0；原有 4 条明确例外仍按原配置处理 |

## 真实增量统计

| 阶段 | 最终校验首轮重新计算 | 首轮复用 | 第二轮重新计算 | 第二轮复用 |
| --- | ---: | ---: | ---: | ---: |
| 过滤 | 45 | 3 | 0 | 48 |
| 转换 | 0 | 153 | 0 | 153 |
| 编译 | 0 | 212 | 0 | 212 |

最终校验首轮重算了过滤，但转换与二进制已在前一轮实际验证中生成并可复用；此前未命中编译缓存的一轮实际执行了 212 次编译。相同内容也可在同一轮复用。编译次数不包含复制兼容别名。最终两轮构建器计时分别约 16.5 秒与 14.2 秒，不包含安装、检出、下载和 Actions 排队；不能据此承诺其他机器或 GitHub runner 的固定速度。

README 后续补充的第 7、8 条也已纳入：Google/Amazon/Cloudflare 的 cn 过滤与 reject 后缀配置改为规则覆盖表达，当前输入下产物仍全部一致；最终精确去重有独立回归，覆盖合并必须显式 merge_covered=true，默认关闭。

## 复现与范围

```sh
python -m unittest discover -s auto/General/tests -v
node --test auto/General/rulekit/filter/cidr/operate.test.mjs
python auto/General/examples/run.py
python auto/General/tools/config_reference.py --check
python auto/General/tools/check_independence.py
python auto/General/tools/compare_outputs.py --original <旧完整目录> --generated <新完整目录> --strict
```

原始本地审计结果保存在 `.build/refactor-audit.json`，大体积测试产物和临时脚本不纳入 Git。HTTP 304/缓存损坏、日期误判边界、依赖变化、严格原行匹配、编译器身份变化和过期源提交保护由回归测试覆盖。

上述本地对照阶段的临时发布模拟仅在本机临时 Git 仓库完成，不涉及 GitHub 分支保护。其后已完成正式发布，结果单独记入 DEPLOYMENT.md；真实网络流量与客户端路由效果仍不在本次验证范围内。后续功能变更按 USAGE.md 先运行完整预览。

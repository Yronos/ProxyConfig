# 从多文件 JSON 迁移到单任务 YAML

当前活动配置已迁移为 `config/tasks/*.yaml`。原来每个应用的 job、filter、remove、add、convert 合成一个文件，原来的独立转换也在此目录。国家变体任务放在 `config/regional/*.yaml`，使用相同顶层结构；GeoIP 保持独立。

本轮改动和实际验证见 [YAML_MIGRATION](docs/YAML_MIGRATION.md)。此文描述配置迁移；首次正式发布的历史记录仍见 [DEPLOYMENT](DEPLOYMENT.md)。

## 新增或调整一个任务

1. 安装 `auto/General/requirements.txt` 中的 YAML 读取依赖。
2. 复制 `examples/task-template.yaml` 为 `config/tasks/my-app.yaml`。
3. 改唯一 `id` 和 `sources`；按需填写 `references`、`filter`、`remove`、`add`。
4. 需要 LIST/TXT 时填 `output`；需要客户端规则时填 `convert.outputs`。客户端输出基础路径不带扩展名。
5. 运行 `python auto/build.py --jobs my-app --plan`，再使用 `--jobs my-app --output auto/General/.build/my-app` 构建。输入全是本地或已经缓存时可加 `--offline`。
6. 检查规则文本及报告，再执行完整预览。工作流已支持 YAML，不用为新应用增加工作流。

完整命令、示例和各参数含义见 [USAGE](docs/USAGE.md) 与 [CONFIGURATION](docs/CONFIGURATION.md)。纯转换与筛选后转换使用相同操作，不再复制两套目录。

## 字段映射

| 旧位置 | 新任务 YAML 中的位置 |
| --- | --- |
| job.json：id / enabled / sources / references / output | 同名顶层字段 |
| job.json：kind=rules | 不必填写；默认普通规则处理 |
| job.json：kind=cidr、operation、split_ipv6 | `cidr.operation`、`cidr.split_ipv6` |
| filter.json：mode、exact_match、preserve_source、coverage、coverage_scope、suffixes、suffix_to_domain、sort、merge_covered | `filter` 下的同名字段 |
| filter.json：地区预设、threshold 与域名分类列表 | `regional` 下同名字段；不必再写 mode=regional |
| remove.json：types / rules / coverage / contains / markers | `remove` 下同名字段 |
| add.json：rules / overrides_exclude | `add` 下同名字段 |
| convert.json：outputs / local / filter | `convert` 下同名字段；日常过滤建议统一写顶层 filter/remove/add |
| 独立转换 JSON：source | 顶层 `sources` 的一个数组项 |
| 独立转换：filter.drop_types / remove / add | 顶层 `remove.types` / `remove.rules` / `add.rules` |
| job.targets 或主配置隐式推导的转换输出 | 显式填写 `convert.outputs`；留空不会自动转换 |
| 主配置 recipe_dirs + conversion_dirs | `task_dirs: [tasks, regional]` |
| policies / compatibility / unsupported / compilers 的 JSON 文件 | 对应同名 `.yaml`，业务值保持原样 |

已有任务已经迁移，无需手工再做一遍。原 49 个任务加 12 个独立转换成为 61 份 YAML，默认启用 60 项；`reject-black` 仍未默认启用。普通任务 46 份，国家变体 15 份。

## 保持原行为的细节

- 旧任务保留 `exact_match=value` 的默认行为，确保已有产物不变。新增模板显式设置 `line` 和 `preserve_source=true`，便于按完整规则行筛选。
- 不用的可选段可写 `remove:`，字段可写 `types:`；空字符串、null 或省略同样使用默认值。`false`、`0`、`[]` 会按各自类型处理，不当成空值。
- `output` 留空只是不写中间文本，过滤仍执行。`convert.outputs` 留空才是不做客户端转换。二者都空可作为其他任务的内存依赖。
- `references` 非空而 `filter.mode` 留空时，仍按默认 exact 删除相同规则。`filter` 留空也保留精确去重。
- 默认不做覆盖合并；只有 `filter.merge_covered: true` 才删除被现有后缀或网段完整覆盖的项。
- `convert.local: true` 只控制是否加入 local 模式。有 `output` 的任务在 local 读取已生成快照，不重新执行顶层筛选。修改过滤请用 full/默认模式验证。
- YAML 的 `remove.types` 始终只影响所属任务，追加也不能恢复该任务已禁用的类型。

## 归档与回退

旧配置和示例原样归档在 `auto/legacy-config/json-v2/`，映射见 [归档说明](../legacy-config/README.md)。原活动 `config/convert`、`config/recipes` 已移走，空 `jobs`、`filter` 已删除；默认构建不扫描历史目录。

旧 JSON 加载能力保留供历史回归使用。回退应恢复配套代码、主配置与目录到原位置；不要把旧 JSON 直接改扩展名当作新任务，也不要将新旧任务同时加入扫描而造成 ID 或输出冲突。无论使用哪种格式，发布器都要求构建和发布 checkout 的配置摘要一致。

新增规则一般不需要改全局配置。仅当修改共享预设、输出兼容、允许的转换例外、原生客户端导入或编译器来源时，才编辑相应全局 YAML。

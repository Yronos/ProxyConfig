# Anywhere 规则构建

在 [config.yaml](config.yaml) 中维护每个规则集的来源、路由、排除项和图标。产物位于 `rules/Anywhere/`；规则超过 100,000 条时自动分片，每个分片都写入配置的图标。

## 配置本地图标

图片放入仓库根目录的 `icons/`，然后在对应规则集填写路径：

```yaml
rulesets:
  - name: AI
    description: 常见 AI 服务
    icons:
      light: icons/function/AI.png
      dark:
    sources:
      - type: remote
        url: https://raw.githubusercontent.com/SukkaLab/ruleset.skk.moe/refs/heads/master/List/non_ip/ai.conf
```

每个规则集只选用一张图片：`light` 有值时使用 `light`；否则使用 `dark`。两者都有值时只选 `light`，不读取 `dark` 的图片。当前 24 个规则集默认填写 `light`，`dark` 留空；也可以清空 `light`，改填 `dark`。只输出所选主题对应的字段，不会同时输出两个字段。

图标完全以当前配置为准。两者都为空或省略 `icons` 时不输出图标字段，之前产物中已有的图标也会在重新构建时移除，无需额外开关。

图标路径从**仓库根目录**开始，不是从 YAML 所在目录或 `rules/` 开始。使用 `icons/` 开头的路径，文件名大小写必须与仓库一致，以便 GitHub 的 Linux 构建环境读取。图标文件必须一并提交到仓库；不支持指向 `icons/` 以外的位置。

构建器读取文件原始字节，用标准库编码为单行 Base64，并写入 `.arrs` 的名称下方：

```text
name = AI
icon-light=<浅色图片的 Base64>
```

上述尖括号为说明占位符。选用 `dark` 时对应输出 `icon-dark=...`。实际文件包含完整的 Base64，不包含图片路径、网址或 `data:image/png;base64,` 前缀。图标随 `.arrs` 一起提供，不需要客户端另外访问 `icons/` 的网址。现有图片为 PNG；程序不缩放、不转码，也不检查图片是否能被客户端解码，因此请使用有效的图片文件。

| 配置方式 | 构建行为 |
| --- | --- |
| 只填写 `light` | 生成 `icon-light` |
| `light` 为空或省略，只填写 `dark` | 生成 `icon-dark` |
| `light` 和 `dark` 都填写 | 只生成 `icon-light`，忽略 `dark` |
| 省略 `icons`、留空、`{}`、`[]`，或两个主题都留空 | 不输出图标字段，也不保留旧产物中的图标 |
| 选中的图片不存在、为空、路径越界或字段格式错误 | 配置校验失败，指出规则集与字段；在下载来源或替换产物之前退出 |

旧的 Base64 写法仍可使用：`icons.light` / `icons.dark` 直接填写 Base64 字符串，或让 `icons` 为包含完整 `icon-light=...`、`icon-dark=...` 的列表；同样按 `light` 优先选择一项，与列表顺序无关。同一列表不能重复定义同一主题。日常维护推荐本地图片路径，避免在 YAML 中维护很长的编码。

图标属于元数据，不参与匹配、去重或主动剔除，也不计入 `catalog.md` / `index.json` 的规则数量。修改图片只改变图标字段；Base64 会增加产物体积，因此尽量使用适合作为小图标的图片。

## 其他字段

| 字段 | 用法 |
| --- | --- |
| `name` | 必填、唯一；决定产物文件名 |
| `description` | 规则集说明，写入文件注释与统计目录 |
| `sources` | 必填、非空列表；可混合本地与远程来源 |
| `sources[].type: local` | `path` 相对 `rules/`，例如 `lite/GitHub.list`；不要再次添加 `rules/` 前缀，也不能引用生成的 `rules/Anywhere/` |
| `sources[].type: remote` | `url` 填写 HTTP(S) 规则地址 |
| `routing` | `1` 为直连、`2` 为拒绝；省略则不写入该字段，使用客户端默认路由 |
| `excluded_values` | 可选字符串列表；按转换后的规则值精确排除，不区分大小写，默认 `[]` |

构建时会清理已识别的来源标记，去重并跳过不支持或无效的规则，随后应用 `excluded_values`。统计目录同时给出最终规则数、主动剔除数和跳过数，具体口径见[统计目录说明](../General/docs/CATALOGS.md)。

## 构建与发布

在仓库根目录执行：

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s auto/Anywhere/tests -v
python -m auto.Anywhere
```

这会直接更新 `rules/Anywhere/`。调试单项时可执行：

```sh
python -m auto.Anywhere --include AI
```

`--include` 可重复指定，但 `catalog.md` / `index.json` 只统计本轮选中的规则集。完整发布前请构建全部规则，避免把单项统计作为全量目录发布。`--config <路径>` 可以使用另一份配置，图标仍从当前仓库根目录读取。

`Build Anywhere Rules` 工作流在 `main` 的 `auto/Anywhere/**`、根目录 `requirements.txt` 或该工作流文件变更时触发，也保留定时与手动执行入口。工作流先运行测试，再生成并提交 `rules/Anywhere/` 的产物。

**仅修改 `icons/` 不会触发 Anywhere 构建。** 替换图片后，等待下一次定时构建，或手动运行 `Build Anywhere Rules`；若同时修改了 `auto/Anywhere/config.yaml`，则仍会因配置变更触发构建。无需手工粘贴 Base64 或编辑生成的 `.arrs`。

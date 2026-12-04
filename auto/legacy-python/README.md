# 已退役的 Python 实现

本目录保存旧过滤/转换脚本和旧 General 工具，保持历史文件内容，供对比或恢复使用。现役入口 `python auto/build.py` 不导入或执行它们。

原路径、现路径、SHA-256 和配方对应关系见 `../General/docs/legacy-map.json`；归档说明见 `../General/docs/LEGACY.md`。

不要直接在归档目录运行旧脚本：部分脚本根据 `__file__` 计算仓库根，移动后的运行位置不同。回退应在独立 checkout 中按映射恢复原路径，并按历史版本配套恢复配置和工作流；不要与正式 Rules v2 同时启用。

`requirements.txt` 是历史 requests/urllib3 依赖表。根目录当前 requirements.txt 只供 Anywhere 使用；Rules v2 不依赖本目录的任何安装文件。

确认不再需要历史对照后，可整体移除此目录。先运行 `python auto/General/tools/check_independence.py` 和完整回归；该工具在不复制任何历史脚本的临时环境中执行新入口。

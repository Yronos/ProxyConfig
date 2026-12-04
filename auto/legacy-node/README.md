# 已退役的 Node.js 实现

这里集中保存旧 `filter_cloudip.js`、`filter_rejectip.js` 和原根目录 package.json/package-lock.json。原内容保留，仅用于历史对照；其中 scripts 仍是历史路径，不作为当前安装或执行入口。

现役 CIDR 公共能力位于 `../General/rulekit/filter/cidr/`，有独立 package.json 和锁文件：

```sh
npm ci --prefix auto/General/rulekit/filter/cidr --ignore-scripts --no-audit --no-fund
```

配置来源、参照、输出位置分别放在配方 JSON，Python 调用公共 `cidr_operate`，不调用这两份历史 JS。

确认不再需要后，本目录可以整体删除，不影响现役 Node.js 依赖。原路径和校验摘要见 `../General/docs/legacy-map.json`。

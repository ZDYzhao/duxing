# dsh-duxing · 笃行技能包（DeepSeek Harness 插件）

把「笃行」体系里的八个 SKILL.md 技能打包成一个 DSH 插件：装上以后，这八个技能直接出现在
DSH 的技能目录里，模型按 description 自动触发，你也可以点名加载。

**这个插件只是壳。** 技能正文、版本、规则全在 `skills/<技能名>/SKILL.md`，这里不发号施令、
不改写、不复制描述——`index.js` 只是把 `SKILL.md` 顶部的 frontmatter 读进来注册一遍。
**改技能请改 `skills/` 里的文件**，不是在 JS 里改。

## 装了以后有什么变化

- 技能列表里多出 8 个技能，来源标记为 `dsh-duxing`（随包技能，优先级 600）：
  `duxing-core`、`first-try-right`、`evidence-first`、`info-credibility`、`deliverable-verify`、`mistake-notebook`、`skill-router`、`self-review`。
- 模型可调用（`modelInvocable`），用户也可点名加载（`userInvocable`），与其他技能一视同仁。
- **不新增工具**，不改工具白名单，不改系统提示，不改工作区文件。
- 技能正文是 `SKILL.md` 去掉 frontmatter 后的部分；`references/` 等附属文件按技能里的相对路径
  从该技能目录读取（提供方把目录作为 `resourceBase` 交给宿主）。

## 八个技能各管什么（v3.3）

| 技能 | PDCA 角色 | 一句话 |
|---|---|---|
| [`duxing-core`](skills/duxing-core/SKILL.md) | 编排层（可选） | 让任意 AI 按 PDCA 循环调度下面三个功能技能：计划用 first-try-right、检查用 evidence-first、处置用 mistake-notebook；动手前先翻错题本 |
| [`first-try-right`](skills/first-try-right/SKILL.md) | P · 计划 | 一遍成：先把目标和路径确认清楚再动手，多步骤/要改文件的任务先出框架卡，减少返工 |
| [`evidence-first`](skills/evidence-first/SKILL.md) | C · 检查 | 证据先行：每条结论可溯源，不凭压缩印象编造细节；说"没有/不存在"之前先界定检索范围 |
| [`mistake-notebook`](skills/mistake-notebook/SKILL.md) | D/A · 执行与处置 | 错题本：确认的坑立即记，同类操作（命令/脚本/批处理/发布）前先翻 `references/MISTAKES.md` 自查 |
| [`skill-router`](skills/skill-router/SKILL.md) | 装备层（可选） | 技能路由：动手前按本机技能库索引挑最合适的技能，无匹配不硬推 |

三个功能技能可各自独立使用；`duxing-core` 把三者串成闭环，`skill-router` 负责选路。

## 安装

这是一个 **Host-only bundle**（无 npm 依赖、无构建步骤）。按 DSH 规范用 `plugin_manager` 安装：

1. 在能调用 `plugin_manager` 的会话（`cordis` 预设）里执行
   `plugin_manager` → `action: install_bundle`，`target` 填**本目录的绝对路径**。
2. 安装需要一次授权；**不要**手改 profile 的 `package.json` / `cordis.patch.yml`，
   那是 `install_bundle` 的职责。
3. 用 `cordis_inspect_query` 确认插件行已注册；bundle 变更需**重启 DSH** 后技能才在新会话生效
   （DSH 对技能目录做启动快照，改磁盘文件不会热更新已在跑的实验实例）。

卸载用 `plugin_manager` 的对应动作，或从 profile 组合里移除 `dsh-duxing` 这一行。

## 目录结构

```
dsh-duxing/
├── package.json          # 插件清单；dsh.bundle.patch 指向 ./cordis.patch.yml
├── cordis.patch.yml      # 组合补丁：insert 一行 id/name = dsh-duxing
├── index.js              # ESM 入口：注册技能提供方，元数据现读 SKILL.md frontmatter
├── LICENSE               # MIT（与仓库根 LICENSE 同源）
├── README.md
└── skills/               # 技能正文，原样复制自本仓库 skills/ 下同名目录
    ├── duxing-core/{SKILL.md, LICENSE}
    ├── first-try-right/{SKILL.md, LICENSE, references/, templates/}
    ├── evidence-first/{SKILL.md, LICENSE}
    ├── mistake-notebook/{SKILL.md, LICENSE, references/}
    └── skill-router/{SKILL.md, LICENSE, scripts/}
```

## 维护须知

- **改技能改 `skills/`**：改完重新走一遍安装（或让 DSH 读到新目录）并重启；`index.js` 不含任何
  技能描述文本，不需要跟着改。
- **技能增删**：`index.js` 顶部的 `SKILL_NAMES` 是白名单，新增技能要把目录名加进去；
  目录名与 `SKILL.md` 里的 `name:` 必须一致，否则该技能被跳过并打印告警。
- **校验**：`node --check index.js` 只查语法；本机没有 node 时该步做不了，如实说明即可。
- **`skill-router/scripts/index.json` 不进版本库**：它是按 `config.json` 的 `scan_roots`
  （默认 `~/.dsh/skills`、`~/.magicore/accounts/*/skills`）生成的**环境相关缓存**，
  含本机绝对路径，由 `build_index.py` 在首次路由时自动重建。插件形式安装时，如果希望
  路由到插件内这份技能库，需要把插件的 `skills/` 目录加进 `skill-router/scripts/config.json`
  的 `scan_roots`。

## 许可

MIT，见 [LICENSE](LICENSE)。

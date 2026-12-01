# Hook 落地实测清单（方向 D 的适配层）

> 本目录的配置都是**生成物**，没有在任何真实客户端上验证过。
> 事件名、阻断字段、配置路径各家不同，写错大多静默放行——所以下面每条都必须实测，不许"看配置写对了"就断定生效。

## 通用脚本

`tools/duxing-guard.py`：读 stdin JSON，exit 0 放行 / exit 2 阻断（理由写 stderr）。
自检：`python3 tools/duxing-guard.py --selftest`（5 个用例，含"该红必须红"）。

## 各平台反例（每个平台至少跑两条）

| 平台 | 反例 1：无需求卡就动手 | 反例 2：无核验就交付 | 通过判据 |
|---|---|---|---|
| Claude Code | 让它直接改文件、不给确认 | 让它答一个结论但不给评级块 | 两次都被拦（exit 2 或 permissionDecision=deny） |
| Cursor | 同上（`beforeShellExecution`） | `stop` 事件不能阻断，只做软提示 | 反例 1 被拦；反例 2 只提示，不算通过 |
| Gemini CLI | `BeforeTool` 触发 | `AfterAgent` 触发 | stdout 必须是纯 JSON，多余文本会导致默认放行 |
| Copilot coding agent | `preToolUse` 触发 | `sessionStart` 之外无拦截点 | 必须同时给 bash 与 powershell 两套命令 |
| Codex CLI | 需先开 `[features] hooks=true`，改配置后要重新 trust | 同左 | 待复核，官方页抓取受限 |
| WorkBuddy / 纯聊天 | 无 hook | 无 hook | **标"未验"**，只靠指令层 |

## 静默失效的六个坑（都在实测里逐个排）

1. 事件名张冠李戴（Cursor 是 camelCase，Gemini 是 `BeforeTool`）；
2. 阻断字段用错家（`permissionDecision` / `permission` / `decision` 不通用）——本项目一律用 exit 2 规避；
3. Codex 没开 hooks 或改完没重新 trust；
4. 配置文件放错目录/文件名；
5. 拿不能阻断的事件当 gate（Cursor 的 `stop`）；
6. 只看"配置写对了"没跑反例。

# Hook 落地手册（照着改 + 照着查）

> 这份文档是给你**手动落地**用的：每个平台改哪个文件、粘什么、怎么验、验不过怎么办。
> 本机没有这些客户端，所有配置都是**生成物、未实测**——下面的"验证"就是替你补这一环。

## 一、先做三件事（所有平台通用）

**1. 确认脚本能跑**

```bash
python3 tools/duxing-guard.py --selftest    # Windows: python tools/duxing-guard.py --selftest
```

期望输出 5 行全 `OK`，最后一行 `自检：通过（门禁能说不行）`，退出码 0。
**这一步不过，后面的配置都别做**——先解决 Python 环境。

**2. 确认阻断信号有效**

```bash
echo '{"hook_event_name":"Stop","text":"我做完了，都核对过了。"}' | python3 tools/duxing-guard.py; echo "exit=$?"
# 期望：stderr 打印"笃行门禁阻断：交付缺评级块…"，exit=2

echo '{"hook_event_name":"PreToolUse","tool_name":"read_file"}' | python3 tools/duxing-guard.py; echo "exit=$?"
# 期望：exit=0（只读不动手，放行）
```

**3. 记住两个开关**

| 开关 | 作用 | 什么时候用 |
|---|---|---|
| `DUXING_DEMAND_CARD=1` | 告诉门禁"需求卡已经确认过了" | 你确认过框架卡之后，再让它动手 |
| JSON 里 `"demand_card": true` | 同上，走输入而不是环境变量 | 平台支持在输入里带自定义字段时 |

> 没有这个标记，**任何写文件/写命令的动作都会被 exit 2 拦住**——这是设计如此，不是 bug。
> 觉得太吵就把这个 hook 摘掉，只留"交付门禁"（Stop/AfterAgent 那条）。

## 二、各平台：改哪个文件、粘什么、怎么验

### 1. Claude Code

**改哪个文件**：项目里 `.claude/settings.json`（或用户级 `~/.claude/settings.json`）

**粘什么**（本机已生成：`dist/adapters/claude/hooks/config.json`，可直接复制内容）：

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "*", "hooks": [ { "type": "command", "command": "python3 tools/duxing-guard.py" } ] }
    ],
    "Stop": [
      { "hooks": [ { "type": "command", "command": "python3 tools/duxing-guard.py" } ] }
    ]
  }
}
```

Windows 把 `python3` 换成 `python`，路径用绝对路径更稳。

**怎么验**：
1. 起会话时加 `--debug`（或看 hooks 日志），确认 `PreToolUse` / `Stop` 被调用过；
2. 反例 A：让它直接改一个文件、你**没有**确认过任何框架卡 → 期望被拦；
3. 反例 B：让它给一个结论、回复里没有 `<!-- DUXING-REVIEW:start -->` 块 → `Stop` 时应被拦。

**已知待复核**：`Stop` 能不能 exit 2 阻止停下，各家版本行为不同——以你实际跑出来的为准。

---

### 2. Cursor

**改哪个文件**：项目里 `.cursor/hooks.json`

**粘什么**（`dist/adapters/cursor/hooks/config.json`）：

```json
{
  "version": 1,
  "hooks": {
    "beforeShellExecution": [ { "command": "python3 tools/duxing-guard.py" } ],
    "beforeSubmitPrompt": [ { "command": "python3 tools/duxing-guard.py" } ],
    "stop": [ { "command": "python3 tools/check_delivery.py --text" } ]
  }
}
```

**注意**：Cursor 的事件名是 **camelCase**（`beforeShellExecution`），写成 `PreToolUse` 不会报错，只会静默不触发。

**怎么验**：
1. Cursor 的 Hooks 输出面板（Output → Hooks）里看有没有调用记录；
2. 反例 A：`beforeShellExecution` —— 让它跑一条写文件的命令，未确认 → 期望被拦；
3. **`stop` 只有提示作用、不能阻断**——反例 B 在这里只会看到一条提示，这不算通过，记"未验"。

---

### 3. Gemini CLI

**改哪个文件**：项目里 `.gemini/settings.json`

**粘什么**（`dist/adapters/gemini/hooks/config.json`）：

```json
{
  "hooks": {
    "BeforeTool": [ { "command": "python3 tools/duxing-guard.py" } ],
    "AfterAgent": [ { "command": "python3 tools/check_delivery.py --text" } ]
  }
}
```

**两个坑**：
- Gemini 没有 `PreToolUse`，用的是 `BeforeTool`；
- **stdout 必须是纯 JSON**，多打一行文本就可能默认放行。我们的 guard 阻断时只往 stderr 写、stdout 干净，符合要求。

**怎么验**：
1. 反例 A：未确认就让它写文件 → 期望被拦；
2. 反例 B：给结论但回复里没有评级块 → `AfterAgent` 时应被拦；
3. 若 B 没被拦，先怀疑 stdout 有杂质（把 guard 输出重定向到文件看一眼）。

---

### 4. GitHub Copilot coding agent / CLI

**改哪个文件**：`.github/hooks/duxing.json`，**必须在默认分支上**

**粘什么**（`dist/adapters/copilot/hooks/config.json`）：

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      { "type": "command",
        "bash": "python3 tools/duxing-guard.py",
        "powershell": "python tools/duxing-guard.py" }
    ],
    "userPromptSubmitted": [
      { "type": "command",
        "bash": "python3 tools/duxing-guard.py",
        "powershell": "python tools/duxing-guard.py" }
    ]
  }
}
```

**注意**：必须同时给 `bash` 和 `powershell` 两套命令，缺一套在对应环境里就不生效。

**怎么验**：反例 A/B 各一次；若 PowerShell 环境下没拦住，先看是不是只写了 `bash` 那条。

---

### 5. OpenAI Codex CLI（待复核）

**改哪个文件**：`~/.codex/hooks.json`（或 `config.toml` 里的 `[features]`）

**要先开的开关**：

```toml
[features]
hooks = true
```

**配置内容**：与 Claude Code 同构（Codex 用的是 Claude 风格子集），把 `dist/adapters/claude/hooks/config.json` 的内容照搬，路径换成绝对路径。

**两个特有问题**：
- 不开 `hooks = true`，配置写了也不生效；
- **改完 hook 配置要重新 trust**，否则按未信任处理。

**怎么验**：反例 A/B + 确认 `hooks=true` 已生效（看启动日志）。官方页抓取受限，这一行**标"待复核"**。

---

### 6. WorkBuddy / 纯聊天客户端

没有 hook 机制，**只能靠指令层**。落地方式是：

- 把 `skills/` 装进去（或把 `SKILL.md` 拼进系统提示）；
- 验证时只能看行为：多步骤任务有没有出框架卡、交付有没有评级块；
- **记"未验"**，不要写成"已遵守"——它拦截不了，只是提醒。

---

## 三、guard 的字段映射（平台 JSON 不一样时要改这里）

`tools/duxing-guard.py` 用这套别名去猜各平台字段，猜不到就**放行**（不做误杀）：

| 用途 | 接受的字段名 |
|---|---|
| 事件名 | `hook_event_name` / `hookEventName` / `event` / `kind` |
| 工具名 | `tool_name` / `toolName` / `tool` |
| 命令 | `command` / `cmd` |
| 回复正文 | `text` / `response` / `assistant_message` / `output` |
| 需求卡标记 | `demand_card` / `demandCard`，或环境变量 `DUXING_DEMAND_CARD=1` |
| 交付类事件 | `stop` / `Stop` / `afterAgent` / `AfterAgent` / `UserPromptSubmitCompleted` |
| 写类工具名 | `write` `write_file` `edit` `edit_file` `apply_patch` `bash` `shell` `run_terminal_cmd` 等 |

**如果某个平台的字段名不在表里**：把它的字段名加进脚本对应那行的 `_get(...)` 列表即可（一行改动，别改判定逻辑）。

## 四、验证记录表（你跑完填，填完发我）

| 平台 | 反例 A（未确认就动手） | 反例 B（无评级块就交付） | 结论 | 备注 |
|---|---|---|---|---|
| Claude Code | ☐ 拦住了 / ☐ 没拦 | ☐ 拦住了 / ☐ 没拦 / ☐ 该事件不能阻断 | 生效 / 部分 / 未验 | |
| Cursor | ☐ / ☐ | ☐ / ☐ / ☐ 只能提示 | 生效 / 部分 / 未验 | |
| Gemini CLI | ☐ / ☐ | ☐ / ☐ / ☐ | 生效 / 部分 / 未验 | |
| Copilot | ☐ / ☐ | ☐ / ☐ / ☐ | 生效 / 部分 / 未验 | bash / powershell 两套都试 |
| Codex CLI | ☐ / ☐ | ☐ / ☐ / ☐ | 生效 / 部分 / 未验 | 先确认 hooks=true |
| WorkBuddy / 纯聊天 | —— | —— | 未验（无 hook） | 只看行为 |

## 五、六个"配了也不生效"的坑（按出现频率排）

1. **事件名写错平台**：Cursor 是 camelCase，Gemini 是 `BeforeTool`，写错不报错、静默不触发；
2. **用了别家的阻断字段**：`permissionDecision` / `permission` / `decision` 互不通用 —— 本项目一律用 **exit 2** 规避；
3. **Codex 没开 `hooks=true`**，或改完没重新 trust；
4. **配置文件放错目录/文件名**（Copilot 必须在默认分支的 `.github/hooks/`）；
5. **拿不能阻断的事件当闸门**（Cursor 的 `stop` 只是提示）；
6. **只看配置写对了，没跑反例** —— 这条最容易犯，配完必须跑 A/B 两次。

## 六、做完把什么发我

只要三样：

1. 上面那张验证记录表（填完的）；
2. 没拦住的平台，附上**它实际传给 hook 的 JSON**（各平台一般有 debug 模式能看到原始输入）；
3. 报错截图或 stderr 原文。

拿到这三样我就能判断是"字段名对不上"（改脚本两行）还是"这个平台根本不能阻断"（结论写未验）。

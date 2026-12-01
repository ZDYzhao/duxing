# -*- coding: utf-8 -*-
"""笃行门禁：平台无关的最小公分母。

协议（刻意只用最通用的部分）：
    从 stdin 读一段 JSON（各平台 hook 的原始输入，字段随平台不同）
    exit 0 = 放行
    exit 2 = 阻断，理由写 stderr

为什么不使用各平台的 JSON 阻断字段：Claude 用 permissionDecision、Cursor 用 permission、
Gemini 用 decision、Copilot 用平台字段——互不通用，写错会静默放行。只用退出码，凡是按
"非零即阻断"实现的客户端都能用；不按退出码实现的客户端，本脚本退化为一句话提示。

两类检查：
    1. 交付门禁（stop / afterAgent / 提交前）：回复或产物里必须有评级块，
       锚点为 <!-- DUXING-REVIEW:start --> … <!-- DUXING-REVIEW:end -->，且块内含"置信卡""核验"。
    2. 动手门禁（PreToolUse / beforeShellExecution）：写类工具在"没有需求卡标记"时阻断。
       标记来源（任一即可）：环境变量 DUXING_DEMAND_CARD=1、JSON 里 demand_card=true。

用法：
    echo '{"hook_event_name":"Stop","text":"..."}' | python3 tools/duxing-guard.py
    python3 tools/duxing-guard.py --selftest
"""

# 注意：Windows 上用 `python`（或 `py -3`）代替 `python3`。
import json
import os
import re
import sys

START = "<!-- DUXING-REVIEW:start -->"
END = "<!-- DUXING-REVIEW:end -->"
WRITE_TOOLS = {
    "write", "write_file", "edit", "edit_file", "str_replace_editor", "apply_patch",
    "bash", "shell", "run_terminal_cmd", "beforeShellExecution", "preToolUse",
}
DELIVERY_EVENTS = {"stop", "Stop", "afterAgent", "AfterAgent", "UserPromptSubmitCompleted"}


def _get(d, *keys):
    for k in keys:
        if isinstance(d, dict) and k in d:
            return d[k]
    return None


def check_delivery(text):
    if not text:
        return True, "没有可检查的文本，放行"
    if START not in text or END not in text:
        return False, "交付缺评级块：请在产物或回复末尾加 %s … %s（含置信卡与自主核验）" % (START, END)
    block = text[text.index(START): text.index(END) + len(END)]
    miss = [k for k in ("置信卡", "核验") if k not in block]
    if miss:
        return False, "评级块里缺：%s" % "、".join(miss)
    return True, "评级块完整"


def check_before_action(payload):
    tool = _get(payload, "tool_name", "toolName", "tool") or ""
    cmd = _get(payload, "command", "cmd") or ""
    is_write = any(w in str(tool).lower() for w in WRITE_TOOLS) or bool(re.search(r">|>>|Set-Content|Out-File", str(cmd)))
    if not is_write:
        return True, "非写操作，放行"
    marked = os.environ.get("DUXING_DEMAND_CARD") == "1" or bool(_get(payload, "demand_card", "demandCard"))
    if marked:
        return True, "已有需求卡标记"
    return False, "动手前没有需求卡：先出框架卡并让用户确认，或显式设置 DUXING_DEMAND_CARD=1 表示已确认"


def evaluate(payload):
    event = _get(payload, "hook_event_name", "hookEventName", "event", "kind") or ""
    text = _get(payload, "text", "response", "assistant_message", "output") or ""
    if event in DELIVERY_EVENTS or (isinstance(text, str) and len(text) > 200):
        return check_delivery(text if isinstance(text, str) else "")
    return check_before_action(payload)


def selftest():
    cases = [
        ("交付缺评级块", {"hook_event_name": "Stop", "text": "我做完了，都核对过了。"}, 2),
        ("交付有评级块", {"hook_event_name": "Stop",
                          "text": START + "\n📊 置信卡 B 15/20\n🔍 自主核验：PASS 2 / 未验 1\n" + END}, 0),
        ("动手无需求卡", {"hook_event_name": "PreToolUse", "tool_name": "write_file"}, 2),
        ("动手有需求卡", {"hook_event_name": "PreToolUse", "tool_name": "write_file", "demand_card": True}, 0),
        ("只读操作放行", {"hook_event_name": "PreToolUse", "tool_name": "read_file"}, 0),
    ]
    ok = True
    for name, payload, want in cases:
        allowed, why = evaluate(payload)
        got = 0 if allowed else 2
        good = got == want
        ok = ok and good
        print("  %-12s 期望 exit %d 实际 %d  %s" % (name, want, got, "OK" if good else "FAIL：" + why))
    print("  自检：%s" % ("通过（门禁能说不行）" if ok else "失败——判定逻辑写错了"))
    return 0 if ok else 2


def main():
    if "--selftest" in sys.argv:
        return selftest()
    raw = sys.stdin.read()
    if not raw.strip():
        print("门禁：没有输入，放行")
        return 0
    try:
        payload = json.loads(raw)
    except Exception:
        print("门禁：输入不是 JSON，放行（不做猜测）", file=sys.stderr)
        return 0
    allowed, why = evaluate(payload)
    if allowed:
        return 0
    print("笃行门禁阻断：" + why, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

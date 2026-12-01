# -*- coding: utf-8 -*-
"""按平台生成 hook 配置样例（生成物，放 dist/adapters/<平台>/hooks/，不入库）。

注意：**这些配置没有在任何真实客户端上验证过**。各平台事件名、阻断字段、配置路径都不同，
落地后必须按 README 的反例清单逐条实测（见 docs/hooks-实测清单.md）。
"""

# 注意：Windows 上用 `python`（或 `py -3`）代替 `python3`。
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

TEMPLATES = {
    "claude": {
        "path": ".claude/settings.json",
        "config": {
            "hooks": {
                "PreToolUse": [{"matcher": "*", "hooks": [
                    {"type": "command", "command": "python3 tools/duxing-guard.py"}]}],
                "Stop": [{"hooks": [
                    {"type": "command", "command": "python3 tools/duxing-guard.py"}]}],
            }
        },
    },
    "cursor": {
        "path": ".cursor/hooks.json",
        "config": {
            "version": 1,
            "hooks": {
                "beforeShellExecution": [{"command": "python3 tools/duxing-guard.py"}],
                "beforeSubmitPrompt": [{"command": "python3 tools/duxing-guard.py"}],
                "stop": [{"command": "python3 tools/check_delivery.py --text"}],
            },
        },
    },
    "gemini": {
        "path": ".gemini/settings.json",
        "config": {
            "hooks": {
                "BeforeTool": [{"command": "python3 tools/duxing-guard.py"}],
                "AfterAgent": [{"command": "python3 tools/check_delivery.py --text"}],
            }
        },
    },
    "copilot": {
        "path": ".github/hooks/duxing.json",
        "config": {
            "version": 1,
            "hooks": {
                "preToolUse": [{"type": "command",
                                "bash": "python3 tools/duxing-guard.py",
                                "powershell": "python tools/duxing-guard.py"}],
                "userPromptSubmitted": [{"type": "command",
                                         "bash": "python3 tools/duxing-guard.py",
                                         "powershell": "python tools/duxing-guard.py"}],
            },
        },
    },
}


def main():
    ap = argparse.ArgumentParser(description="生成各平台 hook 配置样例（未实测）")
    ap.add_argument("--out", default=os.path.join(REPO, "dist", "adapters"))
    a = ap.parse_args()
    for name, t in TEMPLATES.items():
        d = os.path.join(a.out, name, "hooks")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "config.json")
        open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(t["config"], ensure_ascii=False, indent=2) + "\n")
        print("  %-9s → %s（目标位置：%s）" % (name, p, t["path"]))
    print("\n  提醒：以上配置均未在真实客户端验证；落地后跑反例（无需求卡动手 / 无核验交付）确认 exit 2。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

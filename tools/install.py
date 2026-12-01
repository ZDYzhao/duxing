# -*- coding: utf-8 -*-
"""安装笃行技能，并明确告知「哪些技能默认不参与」。

**不猜安装路径**：各平台的技能目录不同，猜错会把文件丢到没用的地方。所以必须二选一：
    --platform <名字>   用内置的平台预设
    --target <目录>     自己给路径
两个都不给时，只打印预设表并退出（退出码 2），不写任何文件。

用法：
    python3 tools/install.py --list-platforms
    python3 tools/install.py --platform claude
    python3 tools/install.py --target ~/my-agent/skills
    python3 tools/install.py --platform claude --dry-run
"""

# 注意：Windows 上用 `python`（或 `py -3`）代替 `python3`。
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MANIFEST = os.path.join(REPO, "install-manifest.json")
NOTICE = os.path.join(REPO, "skills", "INSTALL_NOTICE.md")

# 平台预设：只写各平台**官方约定**的技能目录；不确定的写 None，让用户自己给 --target
PLATFORMS = {
    "claude":  {"path": "~/.claude/skills", "note": "Claude Skills 规范"},
    "cursor":  {"path": None, "note": "Cursor 用 rules，不放技能目录；请用 --target 指向 .cursor/rules"},
    "dsh":     {"path": "~/.dsh/skills", "note": "DeepSeek Harness；也可以直接装 DuXing-for-DSH 插件"},
    "codex":   {"path": None, "note": "OpenAI Codex CLI 无统一技能目录；请用 --target"},
    "gemini":  {"path": None, "note": "Gemini CLI 用扩展/上下文配置；请用 --target"},
    "generic": {"path": None, "note": "任意平台：把 SKILL.md 内容注入系统提示即可，无需落盘"},
}


def load():
    with open(MANIFEST, encoding="utf-8") as f:
        return json.load(f)


def print_platforms():
    print("各平台技能目录（不确定的留空，请用 --target 自己指定）：\n")
    for k, v in PLATFORMS.items():
        print("  %-8s %-22s %s" % (k, v["path"] or "（无固定路径）", v["note"]))
    print("\n用法：python3 tools/install.py --platform <名字>   或   --target <目录>")


def print_notice():
    if os.path.exists(NOTICE):
        print(open(NOTICE, encoding="utf-8").read().strip())
    else:
        print("安装完成：8 项技能；info-credibility 与 self-review 默认不参与，需显式开启。")


def main():
    ap = argparse.ArgumentParser(description="安装笃行技能（不猜路径）")
    ap.add_argument("--platform", choices=sorted(PLATFORMS), default=None)
    ap.add_argument("--target", default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--list-platforms", action="store_true")
    a = ap.parse_args()

    data = load()
    skills = data["skills"]

    if a.list:
        for s in skills:
            print("  %-20s %s" % (s["name"], "默认启用" if s["default_enabled"] else "默认不参与（需显式开启）"))
        return 0

    if a.list_platforms:
        print_platforms()
        return 0

    target = a.target
    if target is None and a.platform:
        preset = PLATFORMS[a.platform]["path"]
        if preset is None:
            print("平台 %s 没有固定技能目录（%s）。" % (a.platform, PLATFORMS[a.platform]["note"]), file=sys.stderr)
            print_platforms()
            return 2
        target = os.path.expanduser(preset)
    if target is None:
        print("没有指定安装位置。技能目录各平台不同，猜错会装到没用的地方。", file=sys.stderr)
        print_platforms()
        return 2

    target = os.path.expanduser(target)
    if a.dry_run:
        print("[dry-run] 将安装到：%s" % target)
        print("[dry-run] 共 %d 项；默认不参与：%s" % (
            len(skills), ", ".join(s["name"] for s in skills if not s["default_enabled"])))
        print()
        print_notice()
        return 0

    os.makedirs(target, exist_ok=True)
    done = []
    for s in skills:
        src = os.path.join(REPO, "skills", s["name"])
        dst = os.path.join(target, s["name"])
        if not os.path.isdir(src):
            print("  跳过（源缺失）：" + s["name"])
            continue
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        done.append(s["name"])
    print("已安装 %d 项到 %s" % (len(done), target))
    print()
    print_notice()
    return 0


if __name__ == "__main__":
    sys.exit(main())

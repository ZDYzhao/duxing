# -*- coding: utf-8 -*-
"""安装笃行技能，并把「哪些技能默认不参与」明确告诉执行安装的 AI 与用户。

用法：
    python3 tools/install.py --dry-run          # 只打印告知，不写文件
    python3 tools/install.py                    # 复制到 ~/.dsh/skills
    python3 tools/install.py --target <目录>     # 复制到指定目录
    python3 tools/install.py --list             # 列技能与默认启用状态
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MANIFEST = os.path.join(REPO, "install-manifest.json")
NOTICE = os.path.join(REPO, "skills", "INSTALL_NOTICE.md")


def load():
    with open(MANIFEST, encoding="utf-8") as f:
        return json.load(f)


def print_notice():
    if os.path.exists(NOTICE):
        print(open(NOTICE, encoding="utf-8").read().strip())
    else:
        print("安装完成：8 项技能；info-credibility 与 self-review 默认不参与，需显式开启。")


def main():
    ap = argparse.ArgumentParser(description="安装笃行技能并告知默认不参与的项")
    ap.add_argument("--target", default=os.path.join(os.path.expanduser("~"), ".dsh", "skills"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    data = load()
    skills = data["skills"]

    if a.list:
        for s in skills:
            print("  %-20s %s" % (s["name"], "默认启用" if s["default_enabled"] else "默认不参与（需显式开启）"))
        return 0

    if a.dry_run:
        print("[dry-run] 将安装到：%s" % a.target)
        print("[dry-run] 共 %d 项；默认不参与：%s" % (
            len(skills), ", ".join(s["name"] for s in skills if not s["default_enabled"])))
        print()
        print_notice()
        return 0

    os.makedirs(a.target, exist_ok=True)
    done = []
    for s in skills:
        src = os.path.join(REPO, "skills", s["name"])
        dst = os.path.join(a.target, s["name"])
        if not os.path.isdir(src):
            print("  跳过（源缺失）：" + s["name"])
            continue
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        done.append(s["name"])
    print("已安装 %d 项到 %s" % (len(done), a.target))
    print()
    print_notice()
    return 0


if __name__ == "__main__":
    sys.exit(main())

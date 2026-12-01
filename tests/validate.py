# -*- coding: utf-8 -*-
"""技能包静态校验：交付前跑一次，能 FAIL 才算有效的检查。

覆盖：目录完整性、frontmatter 合法、description 长度、版本行、跨技能引用、
     插件的技能白名单与 skills/ 目录是否一致、LICENSE 版权署名是否统一。
用法：python tests/validate.py [仓库根目录]
"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, "skills")
REQUIRED = ("SKILL.md", "README.md", "SETUP.md", "LICENSE")

problems = []


def check_frontmatter(name, text):
    m = re.search(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        problems.append("%s: frontmatter 缺失" % name)
        return
    fm = m.group(1)
    nm = re.search(r"^name:\s*(\S+)", fm, re.M)
    if not nm or nm.group(1) != name:
        problems.append("%s: name 与目录不一致" % name)
    ds = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not ds:
        problems.append("%s: 缺 description" % name)
    elif len(ds.group(1).strip().encode("utf-8")) > 512:
        problems.append("%s: description 超过 512 字节" % name)


def main():
    names = sorted(d for d in os.listdir(SKILLS_DIR) if os.path.isdir(os.path.join(SKILLS_DIR, d)))
    for n in names:
        d = os.path.join(SKILLS_DIR, n)
        for f in REQUIRED:
            if not os.path.exists(os.path.join(d, f)):
                problems.append("%s: 缺 %s" % (n, f))
        p = os.path.join(d, "SKILL.md")
        if os.path.exists(p):
            t = open(p, encoding="utf-8").read()
            check_frontmatter(n, t)
            if not re.search(r"^>\s*版本：", t, re.M):
                problems.append("%s: 无版本行" % n)
            for line in t.splitlines():
                if "技能包内" in line:
                    continue
                for ref in re.findall(r"(?<![/\w\-])(?:references/[\w\-.\u4e00-\u9fa5]+\.md)", line):
                    if not os.path.exists(os.path.join(d, ref)):
                        problems.append("%s: 引用不存在 %s" % (n, ref))

    # 插件白名单
    js = os.path.join(ROOT, "dsh-duxing", "index.js")
    if os.path.exists(js):
        js_text = open(js, encoding="utf-8").read()
        m = re.search(r"SKILL_NAMES\s*=\s*\[([^\]]*)\]", js_text, re.S)
        if m:
            listed = re.findall(r"['\"]([\w\-]+)['\"]", m.group(1))
            plugin_dir = os.path.join(ROOT, "dsh-duxing", "skills")
            if os.path.isdir(plugin_dir):
                present = sorted(d for d in os.listdir(plugin_dir) if os.path.isdir(os.path.join(plugin_dir, d)))
                missing = [x for x in present if x not in listed]
                if missing:
                    problems.append("dsh-duxing: 白名单漏了 %s" % missing)
                for x in listed:
                    if x not in present:
                        problems.append("dsh-duxing: 白名单里的 %s 没有对应目录" % x)
                for x in present:
                    for f in ("README.md", "SETUP.md"):
                        if not os.path.exists(os.path.join(plugin_dir, x, f)):
                            problems.append("dsh-duxing/skills/%s: 缺 %s" % (x, f))

    # LICENSE 署名
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for fn in files:
            if fn.upper() != "LICENSE":
                continue
            p = os.path.join(root, fn)
            line = [l for l in open(p, encoding="utf-8").read().splitlines() if "Copyright" in l]
            if line and "虚极笃行" not in line[0]:
                problems.append("%s: 版权署名不一致（%s）" % (os.path.relpath(p, ROOT), line[0].strip()))

    print("检查技能 %d 个，问题 %d 处" % (len(names), len(problems)))
    for x in problems:
        print("  FAIL " + x)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

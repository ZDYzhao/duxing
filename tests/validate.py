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


NEW_INVARIANTS = {
    "duxing-core": ["内置五维置信卡", "三级形态", "必填项", "DUXING-REVIEW:start"],
    "first-try-right": ["第 4.5 级", "跳过开关", "别问了直接做"],
}


def check_new_invariants(root):
    for name, keys in NEW_INVARIANTS.items():
        p = os.path.join(root, "skills", name, "SKILL.md")
        if not os.path.exists(p):
            problems.append("缺 SKILL.md：%s" % name)
            continue
        t = open(p, encoding="utf-8").read()
        for k in keys:
            if k not in t:
                problems.append("%s: 缺少不变量「%s」" % (name, k))
    # 两个可选技能必须写明默认不参与
    for name in ("info-credibility", "self-review"):
        p = os.path.join(root, "skills", name, "SKILL.md")
        if os.path.exists(p):
            d = re.search(r"^description:\s*(.+)$", open(p, encoding="utf-8").read(), re.M)
            if not d or "显式开启" not in d.group(1):
                problems.append("%s: description 未写明「需显式开启」" % name)
    # 关键工具必须在
    for tool in ("install.py", "build_adapters.py", "duxing-guard.py", "check_delivery.py", "gen_hooks.py"):
        if not os.path.exists(os.path.join(root, "tools", tool)):
            problems.append("缺工具：tools/%s" % tool)


def check_paths(root):
    """不变量：通用包不得把某个客户端的路径当默认安装位置。"""
    p = os.path.join(root, "tools", "install.py")
    if os.path.exists(p):
        t = open(p, encoding="utf-8").read()
        if 'default=os.path.join(os.path.expanduser("~"), ".dsh", "skills")' in t:
            problems.append("install.py: 仍把 ~/.dsh/skills 当默认安装路径（通用包不该猜平台）")
        if "--list-platforms" not in t:
            problems.append("install.py: 缺 --list-platforms（各平台路径不同，得让用户能看到）")
    # 生成物不得入库
    idx = os.path.join("skills", "skill-router", "scripts", "index.json")
    if os.path.exists(os.path.join(root, idx)):
        print("  提示：%s 存在（本地生成，已被 .gitignore 忽略，不入库）" % idx)


def check_platform_assumptions(root):
    """不变量：可执行指令里不许出现只在一个平台成立的写法。"""
    win_only = re.compile(r"%USERPROFILE%|%APPDATA%|\$env:[A-Za-z]")
    for base in ("skills",):
        for r, dirs, files in os.walk(os.path.join(root, base)):
            dirs[:] = [d for d in dirs if d not in ("__pycache__",)]
            for fn in files:
                if not fn.endswith(".md"):
                    continue
                p = os.path.join(r, fn)
                for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
                    if win_only.search(ln) and "Windows" not in ln and "windows" not in ln:
                        rel = os.path.relpath(p, root)
                        # 历史记录（MISTAKES）允许保留原样，只查规则/说明文件
                        if "MISTAKES" in rel or "/archive/" in rel or "transcripts" in rel:
                            continue
                        problems.append("%s:%d 用了 Windows 专属写法却没标 Windows：%s" % (rel, i, ln.strip()[:60]))


def _iter_text_targets(root):
    """要检查编码/换行的文件：技能文档、工具脚本、测试、根 README。"""
    for base in ("skills", "tools", "tests"):
        d = os.path.join(root, base)
        for r, dirs, files in os.walk(d):
            dirs[:] = [x for x in dirs if x not in ("__pycache__", ".git")]
            for fn in files:
                if fn.endswith((".md", ".py", ".json", ".yml", ".yaml", ".txt")):
                    yield os.path.join(r, fn)
    p = os.path.join(root, "README.md")
    if os.path.exists(p):
        yield p


def check_encoding_and_newlines(root):
    """不变量：文本文件不带 BOM、不出现 CRLF（台账 5 / 台账 4）。

    在 git 仓库里优先查 blob（避开 Windows checkout 的 autocrlf 干扰）；
    不是 git 仓库时退回查工作区文件。
    """
    import subprocess
    is_git = os.path.isdir(os.path.join(root, ".git"))
    tracked = set()
    if is_git:
        r = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True)
        if r.returncode == 0:
            tracked = {x for x in r.stdout.decode("utf-8", "ignore").split("\0") if x}

    for p in _iter_text_targets(root):
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        if is_git and tracked and rel not in tracked:
            continue
        try:
            if is_git and rel in tracked:
                r = subprocess.run(["git", "-C", root, "show", "HEAD:" + rel], capture_output=True)
                raw = r.stdout if r.returncode == 0 else open(p, "rb").read()
            else:
                raw = open(p, "rb").read()
        except Exception:
            continue
        if raw.startswith(b"\xef\xbb\xbf"):
            problems.append("%s: 带 BOM（会用 PS 5.1 的 Set-Content 写出 BOM，统一用 Python 写）" % rel)
        if b"\r\n" in raw:
            problems.append("%s: 含 CRLF 换行（仓库统一 LF，否则别人 diff 整个文件）" % rel)

def check_windows_only_instruction(root):
    """不变量：可执行命令里不许出现未标注的 Windows 专属写法（台账 1）。"""
    bad = re.compile(r"%USERPROFILE%|%APPDATA%|\$env:[A-Za-z]")
    allow = re.compile(r"Windows|windows|台账|回归清单")
    for base in ("skills", "tools"):
        for r, dirs, files in os.walk(os.path.join(root, base)):
            dirs[:] = [x for x in dirs if x not in ("__pycache__", ".git")]
            for fn in files:
                if not fn.endswith((".md", ".py")):
                    continue
                p = os.path.join(r, fn)
                rel = os.path.relpath(p, root).replace(os.sep, "/")
                if "MISTAKES" in rel or "/archive/" in rel or "transcripts" in rel:
                    continue
                for i, ln in enumerate(open(p, encoding="utf-8", errors="ignore").read().splitlines(), 1):
                    if bad.search(ln) and not allow.search(ln):
                        problems.append("%s:%d 用了 Windows 专属写法却没标 Windows" % (rel, i))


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

    check_new_invariants(ROOT)
    check_paths(ROOT)
    check_platform_assumptions(ROOT)
    check_encoding_and_newlines(ROOT)

    # 插件壳已拆到 DuXing-for-DSH 仓，本仓不再校验插件白名单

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

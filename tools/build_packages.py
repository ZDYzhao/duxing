# -*- coding: utf-8 -*-
"""把笃行拆成两个独立发行包（本文件在仓库内，供他人复现）（内容都取自 git HEAD blob，保证与已推送一致）：

  1) 笃行-通用技能包.zip  —— 纯 SKILL.md 技能集，任何支持技能/提示词的平台都能用（不含插件壳）
  2) 笃行-DSH插件.zip     —— 只含 dsh-duxing 插件（DSH 专用），装上即注册 8 个技能

两个包都写 Unix 属性 + UTF-8 文件名标志，macOS 自带 unzip 也能解。
"""

# 注意：Windows 上用 `python`（或 `py -3`）代替 `python3`。
import os
import subprocess
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.environ.get("DUXING_OUT", os.path.join(REPO, "dist"))

UNIVERSAL = os.path.join(OUT_DIR, "笃行-通用技能包.zip")
PLUGIN = os.path.join(OUT_DIR, "笃行-DSH插件.zip")

# 通用包：技能本体 + 校验脚本 + 说明；不含插件壳
UNIVERSAL_ROOTS = ("skills/", "tests/", "notes/")
UNIVERSAL_FILES = ("README.md", "LICENSE")
UNIVERSAL_PREFIX = "duxing-skills/"

# 插件包：整个 dsh-duxing 目录
PLUGIN_ROOTS = ("dsh-duxing/",)


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True)


def head_files():
    raw = git("ls-tree", "-r", "-z", "--name-only", "HEAD").stdout.decode("utf-8")
    return [n for n in raw.split("\0") if n.strip()]


def pick(all_names, roots, files):
    out = []
    for n in all_names:
        if any(n.startswith(r) for r in roots) or n in files:
            if n.endswith("skill-router/scripts/index.json"):
                continue
            out.append(n)
    return out


def write_zip(path, entries, prefix):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n in entries:
            blob = git("show", "HEAD:" + n).stdout
            zi = zipfile.ZipInfo(prefix + n)
            zi.create_system = 3
            zi.external_attr = (0o644 & 0xFFFF) << 16
            zi.flag_bits |= 0x800
            zi.date_time = (2026, 12, 1, 0, 0, 0)
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, blob)
    return len(entries), os.path.getsize(path) / 1024


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_names = head_files()
    head = git("rev-parse", "--short", "HEAD").stdout.decode().strip()

    uni = pick(all_names, UNIVERSAL_ROOTS, UNIVERSAL_FILES)
    n1, kb1 = write_zip(UNIVERSAL, uni, UNIVERSAL_PREFIX)

    plug = pick(all_names, PLUGIN_ROOTS, ())
    n2, kb2 = write_zip(PLUGIN, plug, "")

    print("  HEAD %s" % head)
    print("  通用技能包: %d 个文件, %.1f KB → %s" % (n1, kb1, os.path.basename(UNIVERSAL)))
    print("  DSH 插件包: %d 个文件, %.1f KB → %s" % (n2, kb2, os.path.basename(PLUGIN)))


if __name__ == "__main__":
    main()

# 用法：
#   python3 tools/build_packages.py                    # 输出到 <repo>/dist
#   DUXING_OUT=~/Desktop python3 tools/build_packages.py

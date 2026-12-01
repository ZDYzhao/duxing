# -*- coding: utf-8 -*-
"""把 skills/ 生成成各平台的技能目录（规则只读，仅做复制与换行转换）。

用法：
    python3 tools/build_adapters.py                  # 输出到 dist/adapters/<平台>/
    python3 tools/build_adapters.py --out <目录>
    python3 tools/build_adapters.py --platform claude
    python3 tools/build_adapters.py --check          # 只比对，不写盘；不一致退出码 1

设计：skills/ 是唯一规则源；平台目录是生成物，禁止反向修改。
"""

# 注意：Windows 上用 `python`（或 `py -3`）代替 `python3`。
import argparse
import filecmp
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SKILLS = os.path.join(REPO, "skills")
PLATFORMS = os.path.join(HERE, "adapters")


def load_manifests():
    out = {}
    for fn in sorted(os.listdir(PLATFORMS)):
        if fn.endswith(".json"):
            with open(os.path.join(PLATFORMS, fn), encoding="utf-8") as f:
                m = json.load(f)
            out[m["platform"]] = m
    return out


def copy_skill(src, dst, newline):
    os.makedirs(dst, exist_ok=True)
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        tdir = os.path.join(dst, rel) if rel != "." else dst
        os.makedirs(tdir, exist_ok=True)
        for fn in files:
            if fn.endswith((".pyc",)):
                continue
            sp, dp = os.path.join(root, fn), os.path.join(tdir, fn)
            if fn.endswith(".md") and newline in ("CRLF", "LF"):
                raw = open(sp, "rb").read().replace(b"\r\n", b"\n")
                if newline == "CRLF":
                    raw = raw.replace(b"\n", b"\r\n")
                open(dp, "wb").write(raw)
            else:
                shutil.copy2(sp, dp)


def build(out_dir, only=None):
    manifests = load_manifests()
    made = {}
    for name, m in manifests.items():
        if only and name != only:
            continue
        dst = os.path.join(out_dir, name, m.get("skills_subdir", "skills"))
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        for sk in sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))):
            copy_skill(os.path.join(SKILLS, sk), os.path.join(dst, sk), m.get("newline", "LF"))
        made[name] = dst
    return made


def check(out_dir):
    """逐文件比对：除换行外必须与 skills/ 完全一致。"""
    manifests = load_manifests()
    bad = []
    for name, m in manifests.items():
        dst_root = os.path.join(out_dir, name, m.get("skills_subdir", "skills"))
        for sk in sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))):
            src_dir, dst_dir = os.path.join(SKILLS, sk), os.path.join(dst_root, sk)
            for root, _, files in os.walk(src_dir):
                rel = os.path.relpath(root, src_dir)
                for fn in files:
                    sp = os.path.join(root, fn)
                    dp = os.path.join(dst_dir, rel, fn) if rel != "." else os.path.join(dst_dir, fn)
                    if not os.path.exists(dp):
                        bad.append("%s/%s 缺 %s" % (name, sk, fn))
                        continue
                    a = open(sp, "rb").read().replace(b"\r\n", b"\n")
                    b = open(dp, "rb").read().replace(b"\r\n", b"\n")
                    if a != b:
                        bad.append("%s/%s/%s 内容不一致" % (name, sk, fn))
    return bad


def main():
    ap = argparse.ArgumentParser(description="生成各平台技能目录（规则源：skills/）")
    ap.add_argument("--out", default=os.path.join(REPO, "dist", "adapters"))
    ap.add_argument("--platform", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    if a.check:
        bad = check(a.out)
        print("检查 %s：%s" % (a.out, "FRESH" if not bad else "%d 处不一致" % len(bad)))
        for x in bad[:10]:
            print("  " + x)
        return 0 if not bad else 1

    made = build(a.out, a.platform)
    for k, v in made.items():
        print("  %-10s → %s" % (k, v))
    bad = check(a.out)
    print("自检：%s" % ("OK（与 skills/ 除换行外一致）" if not bad else "%d 处不一致" % len(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

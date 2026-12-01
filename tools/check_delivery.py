# -*- coding: utf-8 -*-
"""检查交付物里有没有「验收与置信卡」块（方向 F 的固化层）。

用法：
    python3 tools/check_delivery.py 产物1.md 产物2.md
    python3 tools/check_delivery.py --text           # 从 stdin 读一段回复文本
    python3 tools/check_delivery.py --sample         # 自检：正例 exit 0 / 反例 exit 2

规则：Markdown 产物里必须有
    <!-- DUXING-REVIEW:start -->
    ...置信卡 / 自主核验...
    <!-- DUXING-REVIEW:end -->
退出码 0 = 有评级块；2 = 缺失（可直接被 hook 当阻断信号）。
"""

# 注意：Windows 上用 `python`（或 `py -3`）代替 `python3`。
import argparse
import re
import sys

START = "<!-- DUXING-REVIEW:start -->"
END = "<!-- DUXING-REVIEW:end -->"
NEED = ("置信卡", "核验")


def check_text(t):
    if START not in t or END not in t:
        return False, "缺少评级块锚点（%s … %s）" % (START, END)
    block = t[t.index(START):t.index(END) + len(END)]
    miss = [k for k in NEED if k not in block]
    if miss:
        return False, "评级块里缺：%s" % "、".join(miss)
    return True, "OK"


def main():
    ap = argparse.ArgumentParser(description="检查产物是否内嵌「验收与置信卡」")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--text", action="store_true")
    ap.add_argument("--sample", action="store_true")
    a = ap.parse_args()

    if a.sample:
        good = "# 报告\n\n正文\n\n%s\n📊 置信卡 B 15/20\n🔍 自主核验：PASS 2 / 未验 1\n%s\n" % (START, END)
        bad = "# 报告\n\n正文，没有任何评级块。\n"
        r1 = check_text(good)
        r2 = check_text(bad)
        print("  正例：%s（应为 True）" % (r1[0]))
        print("  反例：%s（应为 False，理由：%s）" % (r2[0], r2[1]))
        ok = r1[0] and not r2[0]
        print("  自检：%s" % ("通过" if ok else "失败——检查器不能说不行"))
        return 0 if ok else 2

    if a.text:
        ok, why = check_text(sys.stdin.read())
        print(("PASS " if ok else "FAIL ") + why)
        return 0 if ok else 2

    if not a.files:
        print("没有指定文件")
        return 2
    bad = 0
    for f in a.files:
        try:
            t = open(f, encoding="utf-8").read()
        except Exception as e:
            print("FAIL %s 读不了：%s" % (f, e))
            bad += 1
            continue
        ok, why = check_text(t)
        print("%s %s  %s" % ("PASS" if ok else "FAIL", f, why))
        bad += 0 if ok else 1
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    sys.exit(main())

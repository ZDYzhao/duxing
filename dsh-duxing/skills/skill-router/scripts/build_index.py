# /// script
# requires-python = ">=3.9"
# ///
"""skill-router 索引构建器

扫描 config.json 中 scan_roots 下的所有 SKILL.md，解析 frontmatter 的
name/description，生成 scripts/index.json 供 skill-router 语义匹配使用。

用法：
    uv run scripts/build_index.py                    # 构建/重建索引
    uv run scripts/build_index.py --stats            # 构建并打印统计
    uv run scripts/build_index.py --check            # 只检查新鲜度：FRESH(exit 0) / STALE(exit 3)
    uv run scripts/build_index.py --out <path>       # 构建到指定路径（绕过沙箱写入限制）
"""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = SKILL_DIR / "scripts" / "config.json"
INDEX_PATH = SKILL_DIR / "scripts" / "index.json"


def load_config():
    if not CONFIG_PATH.exists():
        return {"scan_roots": ["~/.magicore/accounts/*/skills"], "exclude": []}
    with open(CONFIG_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    cfg.setdefault("scan_roots", ["~/.magicore/accounts/*/skills"])
    cfg.setdefault("exclude", [])
    return cfg


def expand_roots(patterns):
    """展开 ~、环境变量和 * 通配，返回去重后的实际目录列表。"""
    roots = []
    for pat in patterns:
        p = os.path.expandvars(os.path.expanduser(pat))
        matches = [m for m in glob.glob(p) if os.path.isdir(m)]
        roots.extend(matches if matches else ([p] if os.path.isdir(p) else []))
    seen, out = set(), []
    for r in roots:
        rp = os.path.normpath(r)
        if rp not in seen:
            seen.add(rp)
            out.append(rp)
    return out


def scan_skill_files(roots, excludes):
    """遍历根目录，返回 [(skill_md_path, mtime, dir_name), ...]。"""
    found = []
    for root in roots:
        for dirpath, _dirnames, filenames in os.walk(root):
            if "SKILL.md" not in filenames:
                continue
            dir_name = os.path.basename(dirpath)
            if dir_name in excludes:
                continue
            p = os.path.join(dirpath, "SKILL.md")
            try:
                found.append((p, os.path.getmtime(p), dir_name))
            except OSError:
                continue
    return found


def collect_entries():
    """扫描并按 name 去重，返回与索引一致口径的条目列表（不写文件）。"""
    cfg = load_config()
    roots = expand_roots(cfg["scan_roots"])
    excludes = set(cfg["exclude"])
    entries = {}
    for skill_md, mtime, dir_name in scan_skill_files(roots, excludes):
        try:
            with open(skill_md, encoding="utf-8") as f:
                text = f.read(64 * 1024)
        except (OSError, UnicodeDecodeError):
            continue
        name, desc = parse_frontmatter(text)
        if not name:
            name = dir_name
        entry = {"name": name, "path": os.path.normpath(skill_md), "mtime": mtime,
                 "has_desc": bool(desc)}
        old = entries.get(name)
        if old is None or (entry["has_desc"], entry["mtime"]) > (old["has_desc"], old["mtime"]):
            entries[name] = entry
    return list(entries.values())


def check_fresh():
    """只读快检：索引存在、去重后技能集合一致、无更新的 SKILL.md -> FRESH。"""
    if not INDEX_PATH.exists():
        print("STALE: 索引不存在")
        return 3
    try:
        with open(INDEX_PATH, encoding="utf-8") as f:
            idx = json.load(f)
    except (OSError, ValueError) as e:
        print(f"STALE: 索引不可读 ({e})")
        return 3
    entries = collect_entries()
    indexed = idx.get("skills", [])
    if len(entries) != len(indexed) or {e["path"] for e in entries} != {s.get("path") for s in indexed}:
        print(f"STALE: 技能集合变化（去重后 {len(entries)} vs 索引 {len(indexed)}）")
        return 3
    idx_mtime = os.path.getmtime(INDEX_PATH)
    if max((e["mtime"] for e in entries), default=0) > idx_mtime:
        print("STALE: 有 SKILL.md 比索引新")
        return 3
    print("FRESH")
    return 0


def parse_frontmatter(text):
    """从 SKILL.md 文本中提取 name 和 description（无第三方依赖的简易 YAML 解析）。"""
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n", text, re.DOTALL)
    if not m:
        return None, None
    block = m.group(1)
    name = _yaml_scalar(block, "name")
    desc = _yaml_scalar(block, "description")
    return name, desc


def _yaml_scalar(block, key):
    """提取 key: value，支持单行与 YAML 折叠/保留多行（>、>-、|、|-）。"""
    lines = block.splitlines()
    for i, line in enumerate(lines):
        mm = re.match(rf"^\s*{re.escape(key)}\s*:\s*(.*)$", line)
        if not mm:
            continue
        val = mm.group(1).strip()
        if val in (">", ">-", "|", "|-", ">+", "|+"):
            # 多行：收集后续缩进行
            collected = []
            for nxt in lines[i + 1:]:
                if nxt.strip() == "":
                    continue
                if re.match(r"^\s+\S", nxt) and not re.match(r"^\s*\w+\s*:", nxt):
                    collected.append(nxt.strip())
                else:
                    break
            return " ".join(collected).strip()
        return val.strip('"').strip("'")
    return None


def build_index(out_path=None):
    cfg = load_config()
    roots = expand_roots(cfg["scan_roots"])
    excludes = set(cfg["exclude"])
    skills = []
    seen_names = {}
    for skill_md, mtime, dir_name in scan_skill_files(roots, excludes):
        try:
            with open(skill_md, encoding="utf-8") as f:
                text = f.read(64 * 1024)
        except (OSError, UnicodeDecodeError) as e:
            print(f"[warn] 读取失败 {skill_md}: {e}", file=sys.stderr)
            continue
        name, desc = parse_frontmatter(text)
        if not name:
            name = dir_name
        entry = {
            "name": name,
            "description": desc or "",
            "dir": dir_name,
            "path": os.path.normpath(skill_md),
            "mtime": mtime,
            "source_root": next(r for r in roots if os.path.normpath(skill_md).startswith(r)),
        }
        # 同名去重：保留 description 非空且 mtime 较新的
        if name in seen_names:
            old = skills[seen_names[name]]
            better = (bool(desc), entry["mtime"]) > (bool(old["description"]), old["mtime"])
            if better:
                skills[seen_names[name]] = entry
            continue
        seen_names[name] = len(skills)
        skills.append(entry)

    skills.sort(key=lambda s: s["name"].lower())
    target = Path(out_path) if out_path else INDEX_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "built_at": datetime.now(timezone.utc).isoformat(),
        "scan_roots": roots,
        "skill_count": len(skills),
        "skills": skills,
    }
    with open(target, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return payload, target


def main():
    if "--check" in sys.argv:
        sys.exit(check_fresh())
    out_path = None
    if "--out" in sys.argv:
        i = sys.argv.index("--out")
        if i + 1 >= len(sys.argv):
            print("错误: --out 需要一个路径参数", file=sys.stderr)
            sys.exit(2)
        out_path = sys.argv[i + 1]
    payload, target = build_index(out_path)
    print(f"索引已生成: {target}")
    print(f"扫描根目录: {len(payload['scan_roots'])} 个，技能总数: {payload['skill_count']}")
    if "--stats" in sys.argv:
        empty = [s["name"] for s in payload["skills"] if not s["description"]]
        print(f"description 为空: {len(empty)}" + (f" -> {empty[:10]}" if empty else ""))
        for root in payload["scan_roots"]:
            n = sum(1 for s in payload["skills"] if s["source_root"] == root)
            print(f"  {root}: {n} 个技能")


if __name__ == "__main__":
    main()

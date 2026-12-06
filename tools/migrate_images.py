#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
migrate_images.py — Custom Attachment Location 存量图片迁移工具

功能:
  将笔记中引用的、存放在库根 resources/ 目录的图片，迁移到各笔记所在目录的
  ./assets/<笔记文件名>/ 下，统一重命名为 file-YYYYMMDDHHmmssSSS.<原扩展名>，
  并将笔记中的图片引用改写为 Obsidian Markdown 格式（空 alt，相对路径）:
      ![[Pasted image 20260517154723.png]]      -> ![](assets/插件/file-2026....png)
      ![[Pasted image xxx.png|300]]             -> ![|300](assets/插件/file-2026....png)
      ![alt](resources/Exported%20image%20x.png)-> ![](assets/插件/file-2026....png)

约定(经用户确认):
  - 处理范围: raw/01-09 全部目录; 跳过 .trash / .claude / .obsidian / README.md / CLAUDE.md
  - 共享图片: 移到处理顺序中最先引用它的笔记(归属笔记)目录, 其余笔记以相对路径引用
  - 非图片嵌入(.base/.pdf/.ogg/.mp3/笔记链接)、网络图片一律不动
  - 旧文件统一重命名为 file-时间戳格式; 时间戳取自原文件名中的日期(无则取文件修改时间),
    毫秒取自文件修改时间, 同目录冲突时毫秒递增避让

用法:
  python tools/migrate_images.py --dry-run --target "raw/02-技术笔记/GPU环境/ML/obsidian/插件.md"
  python tools/migrate_images.py --apply  --target <某笔记或某目录>
  python tools/migrate_images.py --apply  --all          # 全库迁移(按 raw/01..09 顺序)
  python tools/migrate_images.py --check                 # 全局自检

断点续跑:
  迁移映射(旧文件名 -> 新路径)持久化在 tools/migration_map.json, 每处理完一篇笔记即保存。
  中断后重新执行 --apply --all 可安全续跑(已迁移的图片不会重复移动, 其链接会被正确改写)。
"""

import argparse
import json
import re
import shutil
import string
import sys
import time
import urllib.parse
from pathlib import Path

# Windows 控制台中文输出保障
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

VAULT = Path(__file__).resolve().parent.parent
RESOURCES = VAULT / "resouces"  # 本库附件目录实际拼写（少一个 r），勿改回 resources
MAP_FILE = VAULT / "tools" / "migration_map.json"
REPORT_DIR = VAULT / "tools" / "migration_reports"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".octet-stream"}

SKIP_DIRS = {".trash", ".claude", ".obsidian", ".git", "resouces", "tools"}
SKIP_FILES = {"README.md", "CLAUDE.md"}

WIKI_EMBED_RE = re.compile(r"!\[\[([^\[\]]+)\]\]")
MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+(?:\s[^)\s]+)*)\)")
ALT_SIZE_RE = re.compile(r"^(.*?)\|(\d+(?:x\d+)?)$")
TS_RE = re.compile(r"^(?:Pasted|Exported) image (\d{14})")

SAFE_CHARS = set(string.ascii_letters + string.digits + "-._~/")


def url_encode_path(p: str) -> str:
    """Obsidian 风格路径编码: 空格/括号/#/% 等转 %XX, 中文等非 ASCII 保留原样。"""
    out = []
    for ch in p:
        if ch in SAFE_CHARS:
            out.append(ch)
        elif ord(ch) > 127:
            out.append(ch)
        else:
            out.append("%%%02X" % ord(ch))
    return "".join(out)


def is_image(p: Path) -> bool:
    return p.suffix.lower() in IMAGE_EXTS


def collect_notes(root: Path):
    """收集 root 下需处理的 .md 文件(应用跳过规则)。root=None 表示全库。"""
    if root and root.is_file():
        return [root]
    base = root if root else VAULT
    notes = []
    for p in base.rglob("*.md"):
        rel = p.relative_to(VAULT)
        parts = set(rel.parts[:-1])
        if parts & SKIP_DIRS:
            continue
        if p.name in SKIP_FILES:
            continue
        notes.append(p)
    return notes


def note_order_key(p: Path):
    """排序: 按相对路径, 一级目录自然分组(数学/编程/...)。"""
    return (0, 0, p.relative_to(VAULT).as_posix())


def load_map():
    if MAP_FILE.exists():
        return json.loads(MAP_FILE.read_text(encoding="utf-8"))
    return {}


def save_map(mig_map):
    MAP_FILE.write_text(
        json.dumps(mig_map, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def resolve_to_resources(note_dir: Path, raw_target: str):
    """把笔记中的引用目标解析为根 resources/ 下的图片文件; 不属于则返回 None。
    raw_target 为未解码的 URL。"""
    t = urllib.parse.unquote(raw_target.strip()).replace("\\", "/")
    t = re.sub(r"^./", "", t)
    candidates = []
    if t.startswith("/"):
        candidates.append(VAULT / t.lstrip("/"))
    if not re.match(r"^resou?rces/", t) and not t.startswith("/"):
        candidates.append(note_dir / t)  # 笔记相对路径
    candidates.append(VAULT / t.lstrip("/"))  # 库根相对路径
    if "/" not in t:
        candidates.append(RESOURCES / t)  # 裸文件名 -> resouces 下同名
    else:
        candidates.append(RESOURCES / re.sub(r"^resou?rces/", "", t))
    for c in candidates:
        try:
            if c.is_file() and c.parent.resolve() == RESOURCES.resolve() and is_image(c):
                return c
        except OSError:
            continue
    return None


def fmt_ref(param, rel_posix, escaped):
    """生成新的 Markdown 格式图片引用(空 alt; 尺寸参数放 alt 位)。"""
    enc = url_encode_path(rel_posix)
    if param:
        head = "\\|" if escaped else "|"
        return f"![{head}{param}]({enc})"
    return f"![]({enc})"


def parse_refs(note_path: Path, content: str, mig_map: dict | None = None):
    """解析笔记中所有指向 resources/ 图片的引用(含已被先前笔记迁移走的, 经 mig_map 回退解析)。"""
    note_dir = note_path.parent
    mig_map = mig_map or {}
    spans = []

    def locate(raw_target: str):
        """返回 (文件对象或None, 映射键或None)。"""
        f = resolve_to_resources(note_dir, raw_target)
        if f:
            return f, f.name
        # 文件已被迁走: 解码后的目标名若在映射中, 视为命中
        name = Path(urllib.parse.unquote(raw_target.strip())).name
        if name in mig_map:
            return None, name
        return None, None

    for m in WIKI_EMBED_RE.finditer(content):
        inner = m.group(1)
        parts = re.split(r"\\\||\|", inner)
        name = parts[0].strip()
        param = parts[1].strip() if len(parts) > 1 and parts[1].strip() else None
        escaped = "\\|" in inner
        f, key = locate(name)
        if not key:
            continue
        spans.append({"s": m.start(), "e": m.end(), "file": f, "fname": key,
                      "param": param, "escaped": escaped, "orig": m.group(0), "form": "wiki"})

    for m in MD_IMAGE_RE.finditer(content):
        alt, target = m.group(1), m.group(2).strip()
        if target.startswith(("http://", "https://", "data:")):
            continue
        f, key = locate(target)
        if not key:
            continue
        am = ALT_SIZE_RE.match(alt.strip())
        param = am.group(2) if am else None
        spans.append({"s": m.start(), "e": m.end(), "file": f, "fname": key,
                      "param": param, "escaped": False, "orig": m.group(0), "form": "md"})

    spans.sort(key=lambda x: x["s"])
    return spans


def make_timestamp(fname: str, mtime: float):
    """时间戳策略: 文件名含日期(Pasted/Exported image)则用之, 否则用 mtime; 毫秒取 mtime。"""
    m = TS_RE.match(fname)
    if m:
        base = m.group(1)
    else:
        base = time.strftime("%Y%m%d%H%M%S", time.localtime(mtime))
    ms = int(round(mtime * 1000)) % 1000
    return base, ms


def unique_target_name(tdir: Path, base: str, ms: int, ext: str) -> str:
    for bump in range(1000):
        cand = f"file-{base}{(ms + bump) % 1000:03d}{ext}"
        if not (tdir / cand).exists():
            return cand
    # 极端兜底: 毫秒用尽则整体后移 1 秒重试
    dt = time.strptime(base, "%Y%m%d%H%M%S")
    nxt = time.mktime(dt) + 1
    return unique_target_name(tdir, time.strftime("%Y%m%d%H%M%S", time.localtime(nxt)),
                              int(round(nxt * 1000)) % 1000, ext)


def rel_posix_from(note_dir: Path, target: Path) -> str:
    r = Path(__import__("os").path.relpath(str(target), str(note_dir)))
    return r.as_posix()


def process_note(note_path: Path, mig_map: dict, dry_run: bool):
    """处理单篇笔记。返回 (改写处数, [移动记录], [(orig, new)行级对比], 错误列表)。"""
    raw = note_path.read_bytes()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        return 0, [], [], [f"非UTF-8编码, 跳过: {note_path}"]

    spans = parse_refs(note_path, content, mig_map)
    if not spans:
        return 0, [], [], []

    note_dir = note_path.parent
    note_stem = note_path.stem
    moves, diffs, errors = [], [], []
    rewritten = 0

    for sp in spans:
        fname = sp["fname"]
        f = sp["file"]
        if fname in mig_map:
            new_vault_rel = mig_map[fname]["new"]
            target_abs = VAULT / new_vault_rel
            if not target_abs.is_file() and not mig_map[fname].get("preview"):
                errors.append(f"映射指向的文件不存在: {fname} -> {new_vault_rel}")
                continue
        else:
            if f is None:
                errors.append(f"内部错误: 无文件对象且无映射: {fname}")
                continue
            tdir = note_dir / "assets" / note_stem
            base, ms = make_timestamp(fname, f.stat().st_mtime)
            new_name = unique_target_name(tdir, base, ms, f.suffix)
            target_abs = tdir / new_name
            new_vault_rel = target_abs.relative_to(VAULT).as_posix()
            if dry_run:
                mig_map[fname] = {"new": new_vault_rel, "owner": note_path.relative_to(VAULT).as_posix(),
                                  "preview": True}
            else:
                tdir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(target_abs))
                mig_map[fname] = {"new": new_vault_rel, "owner": note_path.relative_to(VAULT).as_posix()}
            moves.append({"from": f"resources/{fname}", "to": new_vault_rel})

        rel = rel_posix_from(note_dir, target_abs)
        sp["new_text"] = fmt_ref(sp["param"], rel, sp["escaped"])

    if not any("new_text" in sp for sp in spans):
        return 0, moves, diffs, errors

    if dry_run:
        for sp in spans:
            if "new_text" in sp:
                rewritten += 1
                diffs.append((sp["orig"], sp["new_text"]))
        return rewritten, moves, diffs, errors

    # 从后往前替换, 避免偏移失效
    for sp in sorted([s for s in spans if "new_text" in s], key=lambda x: -x["s"]):
        content = content[: sp["s"]] + sp["new_text"] + content[sp["e"] :]
        diffs.append((sp["orig"], sp["new_text"]))
        rewritten += 1

    note_path.write_bytes(content.encode("utf-8"))
    return rewritten, moves, diffs, errors


def run(apply: bool, target: Path | None):
    mig_map = load_map()
    notes = collect_notes(target)
    notes.sort(key=note_order_key)
    total_moves, total_rewrites, all_errors = 0, 0, []
    touched = set()

    current_group = None
    group_stat = {"notes": 0, "moves": 0, "rewrites": 0}

    def flush_group(label):
        if group_stat["notes"]:
            print(f"  ▶ 进度-已完成 {label} 目录的处理: {group_stat['notes']} 篇笔记, "
                  f"迁移 {group_stat['moves']} 张图片, 改写 {group_stat['rewrites']} 处链接")

    for note in notes:
        rel = note.relative_to(VAULT).as_posix()
        m = re.match(r"^([^/]+)/", rel)
        group = m.group(1) if m else "库根目录"
        if target is None and group != current_group:
            flush_group(current_group)
            current_group = group
            group_stat = {"notes": 0, "moves": 0, "rewrites": 0}

        n, moves, diffs, errors = process_note(note, mig_map, dry_run=not apply)
        if errors:
            all_errors.extend(errors)
        if n == 0 and not moves:
            continue
        group_stat["notes"] += 1
        group_stat["moves"] += len(moves)
        group_stat["rewrites"] += n
        total_moves += len(moves)
        total_rewrites += n
        touched.add(rel)
        mode = "DRY-RUN" if not apply else "APPLY"
        print(f"[{mode}] {rel}")
        for mv in moves:
            print(f"    移动: {mv['from']}")
            print(f"      -> {mv['to']}")
        for orig, new in diffs[:6]:
            print(f"    链接: {orig}  →  {new}")
        if len(diffs) > 6:
            print(f"    ... 另有 {len(diffs)-6} 处链接改写")
        if apply:
            save_map(mig_map)

    if target is None:
        flush_group(current_group)

    print()
    print(f"=== 完成: {len(touched)} 篇笔记 | 迁移图片 {total_moves} 张 | 改写链接 {total_rewrites} 处 ===")
    if all_errors:
        print(f"⚠ 错误 {len(all_errors)} 条:")
        for e in all_errors[:20]:
            print(f"  - {e}")
    if apply and total_moves:
        print("断点映射已保存:", MAP_FILE.relative_to(VAULT).as_posix())
    return total_moves, total_rewrites, all_errors


def check():
    """全局自检。"""
    mig_map = load_map()
    notes = sorted(collect_notes(None), key=note_order_key)
    problems, remaining, dead_links = [], [], []

    for note in notes:
        try:
            content = note.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"非UTF-8: {note}")
            continue
        note_dir = note.parent
        for m in WIKI_EMBED_RE.finditer(content):
            name = re.split(r"\\\||\|", m.group(1))[0].strip()
            f = resolve_to_resources(note_dir, name)
            hit = f is not None or Path(name).name in mig_map
            if hit:
                remaining.append((note.relative_to(VAULT).as_posix(), m.group(0)))
        for m in MD_IMAGE_RE.finditer(content):
            alt, target = m.group(1), m.group(2).strip()
            if target.startswith(("http://", "https://", "data:")):
                continue
            t = urllib.parse.unquote(target).replace("\\", "/")
            if re.match(r"^(?:\./|/|\.\./)*(?:resou?rces/)", t) or \
                    Path(t).name in mig_map:
                remaining.append((note.relative_to(VAULT).as_posix(), m.group(0)))
                continue
            probe = note_dir / re.sub(r"^./", "", t)
            if not probe.is_file():
                dead_links.append((note.relative_to(VAULT).as_posix(), m.group(0)))

    leftovers = [p for p in RESOURCES.iterdir() if p.is_file()]
    unused_by_skipped = set()
    skip_texts = []
    for d in SKIP_DIRS - {"resources", "resouces", "tools", ".git"}:
        for p in (VAULT / d).rglob("*.md") if (VAULT / d).exists() else []:
            try:
                skip_texts.append(p.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                pass
    for name in ("README.md", "CLAUDE.md"):
        p = VAULT / name
        if p.exists():
            skip_texts.append(p.read_text(encoding="utf-8", errors="ignore"))

    for p in leftovers:
        for txt in skip_texts:
            if p.name in txt:
                unused_by_skipped.add(p.name)
                break

    size = sum(p.stat().st_size for p in leftovers)
    print("========== 全局自检报告 ==========")
    print(f"1) 残留 resources 图片引用: {len(remaining)} 处")
    for f, o in remaining[:15]:
        print(f"   - {f}: {o}")
    print(f"2) 疑似死链(相对路径无法解析的本地图片): {len(dead_links)} 处")
    for f, o in dead_links[:15]:
        print(f"   - {f}: {o}")
    print(f"3) resources/ 剩余文件: {len(leftovers)} 个, 共 {size/1024/1024:.1f} MB")
    print(f"   其中被跳过文件(.trash/README/CLAUDE/示例)提及: {len(unused_by_skipped)} 个")
    for n in sorted(unused_by_skipped)[:10]:
        print(f"   - {n}")
    print(f"4) 断点映射条目: {len(mig_map)} 条")
    missing = [k for k, v in mig_map.items() if not (VAULT / v["new"]).is_file()]
    print(f"   映射指向文件缺失: {len(missing)} 条")
    print("==================================")
    return problems + [f"{f}: {o}" for f, o in remaining + dead_links]


def main():
    ap = argparse.ArgumentParser(description="Custom Attachment Location 存量图片迁移")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true", help="演练: 不移动文件不改写笔记")
    g.add_argument("--apply", action="store_true", help="实际执行迁移")
    g.add_argument("--check", action="store_true", help="全局自检")
    ap.add_argument("--target", help="限定目标: 某篇笔记或某个目录(默认全库)")
    ap.add_argument("--all", action="store_true", help="全库迁移(与 --target 二选一)")
    args = ap.parse_args()

    if args.check:
        check()
        return
    if args.all and args.target:
        ap.error("--all 与 --target 不可同时使用")
    root = VAULT if args.all else (VAULT / args.target if args.target else None)
    if args.target:
        root = VAULT / args.target
        if not root.exists():
            print(f"目标不存在: {root}")
            sys.exit(1)
    if not root and not args.all:
        ap.error("请指定 --all 或 --target")
    if root is None:
        root = VAULT

    run(apply=args.apply, target=root if args.target else None)


if __name__ == "__main__":
    main()

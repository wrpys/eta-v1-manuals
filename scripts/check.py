#!/usr/bin/env python3
"""文档检查脚本：核对 book.yaml 章节、图片引用、编码和术语。

用法：
    python scripts/check.py                 # 检查 books/ 下所有手册
    python scripts/check.py books/etatrade  # 只检查一本手册
"""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parent.parent


def load_forbidden():
    """从 shared/glossary.md 读取禁用写法。"""
    forbidden = []
    g = ROOT / "shared" / "glossary.md"
    if not g.exists():
        return forbidden
    for line in g.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or "---" in line or "禁用写法" in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 4 and cells[3]:
            forbidden += [x.strip() for x in cells[3].split("、") if x.strip()]
    return forbidden


def load_chapters(book_dir):
    book = book_dir / "book.yaml"
    if not book.exists():
        return None
    text = book.read_text(encoding="utf-8")
    if yaml:
        return yaml.safe_load(text).get("chapters", [])
    chapters, in_list = [], False
    for line in text.splitlines():
        if line.startswith("chapters:"):
            in_list = True
            continue
        if in_list:
            m = re.match(r"\s+-\s+(\S+)", line)
            if m:
                chapters.append(m.group(1))
            elif line.strip() and not line.startswith(" "):
                break
    return chapters


def check_book(book_dir):
    """返回问题列表，每项为 (level, message)。"""
    issues = []
    chapters = load_chapters(book_dir)
    if chapters is None:
        return [("ERROR", f"缺少 {book_dir / 'book.yaml'}")]
    forbidden = load_forbidden()

    for rel in chapters:
        f = book_dir / rel
        if not f.exists():
            issues.append(("ERROR", f"book.yaml 引用的章节不存在：{rel}"))
            continue

        raw = f.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            issues.append(("ERROR", f"{rel} 带 BOM，请保存为 UTF-8 无 BOM"))
        if b"\r\n" in raw:
            issues.append(("WARN", f"{rel} 使用 CRLF 换行，建议改为 LF"))
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            issues.append(("ERROR", f"{rel} 不是 UTF-8 编码"))
            continue

        for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", text):
            img = m.group(1)
            if img.startswith("http"):
                continue
            if not (f.parent / img).resolve().exists():
                issues.append(("ERROR", f"{rel} 引用的图片不存在：{img}"))

        for word in forbidden:
            if word and word in text:
                issues.append(("WARN", f"{rel} 出现禁用写法: {word}"))

    registered = set(chapters)
    chapters_dir = book_dir / "chapters"
    if chapters_dir.exists():
        for f in chapters_dir.rglob("*.md"):
            rel = f.relative_to(book_dir).as_posix()
            if rel not in registered:
                issues.append(("WARN", f"章节未登记到 book.yaml：{rel}"))

    return issues


def main():
    targets = sys.argv[1:]
    if not targets:
        targets = sorted(
            str(p.relative_to(ROOT)).replace("\\", "/")
            for p in (ROOT / "books").iterdir()
            if p.is_dir() and (p / "book.yaml").exists()
        )
    has_error = False
    total = 0
    for t in targets:
        book_dir = ROOT / t
        print(f"== {t}")
        issues = check_book(book_dir)
        if issues:
            for level, msg in issues:
                print(f"  [{level}] {msg}")
                total += 1
                if level == "ERROR":
                    has_error = True
        else:
            print("  OK")
    print(f"\n共 {total} 个问题")
    sys.exit(1 if has_error else 0)


if __name__ == "__main__":
    main()

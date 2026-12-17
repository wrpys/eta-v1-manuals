#!/usr/bin/env python3
"""构建手册：合并章节 → Pandoc HTML → Edge 打印 PDF。

用法：
    python scripts/build.py books/etatrade            # 生成 build/etatrade.html 和 .pdf
    python scripts/build.py books/etatrade --no-pdf   # 只生成 HTML
    python scripts/build.py books/etatrade --edition customers/customer-a
"""
import argparse
import datetime as dt
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("需要 PyYAML：pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"

PANDOC_CANDIDATES = [
    shutil.which("pandoc"),
    os.path.expandvars(r"%LOCALAPPDATA%\Pandoc\pandoc.exe"),
    r"C:\Program Files\Pandoc\pandoc.exe",
    r"C:\soft\pandoc\pandoc-3.3\pandoc.exe",
]
EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find(candidates):
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def read(p):
    return p.read_text(encoding="utf-8")


def resolve_image_paths(text, chapter_file, build_dir):
    """把章节里的相对图片路径改写为相对于 build 目录的绝对路径（file://）。"""
    def repl(m):
        alt, img = m.group(1), m.group(2)
        if img.startswith("http"):
            return m.group(0)
        target = (chapter_file.parent / img).resolve()
        if not target.exists():
            print(f"[WARN] 图片不存在，已用占位文字替代：{img}")
            return f"> **[缺失图片]** {alt}（{img}）"
        return f"![{alt}]({target.as_uri()})"
    return re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", repl, text)


def load_chapters(book_dir, edition):
    """按 book.yaml 顺序读取章节；若有 edition，允许其覆盖或追加章节。"""
    meta = yaml.safe_load(read(book_dir / "book.yaml"))
    chapters = list(meta.get("chapters", []))

    ed_meta = None
    if edition:
        ed_dir = book_dir / "editions" / edition
        ed_meta_path = ed_dir / "edition.yaml"
        if not ed_meta_path.exists():
            sys.exit(f"找不到版本定义：{ed_meta_path}")
        ed_meta = yaml.safe_load(read(ed_meta_path))
        allowed = ed_meta.get("chapters")
        if allowed:
            chapters = allowed
        # 版本差异章节覆盖通用章节
        for i, rel in enumerate(chapters):
            override = ed_dir / rel
            if override.exists():
                chapters[i] = ("EDITION", edition, rel)
    return meta, chapters, ed_meta


def read_chapter(book_dir, item):
    if isinstance(item, tuple):
        _, edition, rel = item
        return read(book_dir / "editions" / edition / rel), book_dir / "editions" / edition / rel
    return read(book_dir / item), book_dir / item


def build(book_rel, edition=None, pdf=True):
    book_dir = ROOT / book_rel
    meta, chapters, ed_meta = load_chapters(book_dir, edition)
    title = meta["title"]
    revision = meta.get("revision", "R001")
    edition_name = (ed_meta or {}).get("title") or "通用版"
    out_id = meta["id"] + ("-" + edition.split("/")[-1] if edition else "")
    out_dir = BUILD / out_id
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 组合正文
    parts = []
    for item in chapters:
        text, f = read_chapter(book_dir, item)
        parts.append(resolve_image_paths(text, f, out_dir))
    body = "\n\n".join(parts)

    # 2. 修订记录
    changelog = book_dir / "CHANGELOG.md"
    changelog_md = read(changelog) if changelog.exists() else ""

    # 3. 封面
    cover = read(ROOT / "templates" / "cover.html")
    replace = {
        "{{PRODUCT}}": meta.get("product", ""),
        "{{TITLE}}": title,
        "{{EDITION}}": edition_name,
        "{{SOFTWARE_VERSION}}": meta.get("software_version", ""),
        "{{REVISION}}": revision,
        "{{DATE}}": dt.date.today().isoformat(),
        "{{COMPANY}}": meta.get("company", ""),
    }
    for k, v in replace.items():
        cover = cover.replace(k, str(v))

    # 4. Pandoc：正文 + 修订记录 → HTML 片段
    tmp_md = out_dir / "_body.md"
    tmp_md.write_text(body + "\n\n" + changelog_md, encoding="utf-8")
    pandoc = find(PANDOC_CANDIDATES)
    if not pandoc:
        sys.exit("找不到 pandoc，请先安装")
    css_src = (ROOT / "templates" / "print.css").resolve().as_uri()
    cmd = [
        pandoc, str(tmp_md), "-f", "markdown", "-t", "html5",
        "--toc", "--toc-depth=2", "--metadata", f"title={title}",
        "--standalone", "--embed-resources",
        "-c", css_src,
        "-o", str(out_dir / "body.html"),
    ]
    subprocess.run(cmd, check=True)
    body_html = read(out_dir / "body.html")
    # 取 <body> 内部
    m = re.search(r"<body[^>]*>(.*)</body>", body_html, re.S)
    inner = m.group(1) if m else body_html
    # 去掉 pandoc 自动加的标题块，封面已包含标题
    inner = re.sub(r'<header id="title-block-header">.*?</header>', "", inner, flags=re.S)

    css = read(ROOT / "templates" / "print.css")
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{title} - {edition_name}</title>
<style>
{css}
</style>
</head>
<body>
{cover}
{inner}
</body>
</html>
"""
    html_path = out_dir / f"{out_id}.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML: {html_path}")

    if not pdf:
        return

    # 5. Edge 打印 PDF
    edge = find(EDGE_CANDIDATES)
    if not edge:
        sys.exit("找不到 Edge")
    pdf_path = out_dir / f"{out_id}.pdf"
    profile = out_dir / "_edge-profile"
    cmd = [
        edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        f"--user-data-dir={profile}", f"--print-to-pdf={pdf_path}", html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True, timeout=120)
    shutil.rmtree(profile, ignore_errors=True)
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    print(f"PDF:  {pdf_path}")
    print(f"SHA256: {digest}")
    return pdf_path, digest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("book")
    ap.add_argument("--edition", help="editions/ 下的子目录，如 customers/customer-a")
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    build(a.book, a.edition, pdf=not a.no_pdf)


if __name__ == "__main__":
    main()

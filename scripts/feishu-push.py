#!/usr/bin/env python3
"""飞书推送：把 Git 章节 Markdown 转成飞书 DocxXML 并写入飞书文档。

用法：
    python scripts/feishu-push.py books/etatrade/chapters/login.md            # 新建飞书文档
    python scripts/feishu-push.py books/etatrade/chapters/login.md --update   # 覆盖已映射的文档
    python scripts/feishu-push.py books/etatrade/chapters/login.md --dry-run  # 只打印 XML

说明：
    - 首次推送会在 publishing/feishu-map.yaml 登记文档 token。
    - --update 需要 feishu-map.yaml 中已有映射，会用 overwrite 覆盖全文，
      **飞书侧未收稿的修改会丢失**，执行前先 feishu-pull。
    - 支持：标题、段落、无序/有序列表、粗体/斜体/行内代码、引用块、图片。
      列表项内嵌图片会被提升为独立图片块（飞书不支持嵌套）。
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "publishing" / "feishu-map.yaml"


# ---------- Markdown → DocxXML ----------
INLINE = re.compile(r"(\*\*.+?\*\*|__.+?__|`[^`]+`)")

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def inline(text):
    out = []
    pos = 0
    for m in INLINE.finditer(text):
        out.append(esc(text[pos:m.start()]))
        s = m.group(0)
        if s.startswith("**"):
            out.append(f"<b>{esc(s[2:-2])}</b>")
        elif s.startswith("__"):
            out.append(f"<em>{esc(s[2:-2])}</em>")
        else:
            out.append(f"<code>{esc(s[1:-1])}</code>")
        pos = m.end()
    out.append(esc(text[pos:]))
    return "".join(out)

def md_to_xml(md, rel_path, title):
    """把仓库 Markdown 转成 DocxXML。图片路径转为 @./ 相对仓库根目录。"""
    chapter_dir = (ROOT / rel_path).parent
    lines = md.replace("\r\n", "\n").split("\n")
    out = [f"<title>{esc(title)}</title>"]
    i = 0
    list_type = None  # 'ul' | 'ol'
    def close_list():
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        # 空行
        if not s:
            close_list()
            i += 1
            continue
        # 图片（含缩进在列表项下的）
        m = re.match(r"!\[([^\]]*)\]\(([^)\s]+)\)", s)
        if m:
            close_list()
            img = (chapter_dir / m.group(2)).resolve()
            rel = img.relative_to(ROOT).as_posix() if str(img).startswith(str(ROOT)) else None
            if rel is None or not img.exists():
                print(f"[WARN] 图片不存在：{m.group(2)}")
            else:
                out.append(f'<img path="@./{rel}" caption="{esc(m.group(1))}"/>')
            i += 1
            continue
        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            close_list()
            out.append(f"<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>")
            i += 1
            continue
        # 引用块
        if s.startswith(">"):
            close_list()
            body = s.lstrip("> ").strip()
            out.append(f"<blockquote><p>{inline(body)}</p></blockquote>")
            i += 1
            continue
        # 有序列表
        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            if list_type != "ol":
                close_list(); out.append("<ol>"); list_type = "ol"
            out.append(f"<li><p>{inline(m.group(2))}</p></li>")
            i += 1
            continue
        # 无序列表
        m = re.match(r"^[-*]\s+(.*)$", s)
        if m:
            if list_type != "ul":
                close_list(); out.append("<ul>"); list_type = "ul"
            out.append(f"<li><p>{inline(m.group(1))}</p></li>")
            i += 1
            continue
        # 普通段落
        close_list()
        out.append(f"<p>{inline(s)}</p>")
        i += 1
    close_list()
    return "\n".join(out)


# ---------- 映射与 lark-cli ----------
def load_map():
    if MAP.exists():
        data = yaml.safe_load(MAP.read_text(encoding="utf-8")) or {}
        return {d["path"]: d for d in data.get("documents", [])}
    return {}

def save_map(entries):
    MAP.write_text(yaml.safe_dump({"documents": list(entries.values())}, allow_unicode=True, sort_keys=False), encoding="utf-8")

def cli(*args, content_file=None):
    exe = shutil.which("lark-cli")
    if not exe:
        sys.exit("找不到 lark-cli")
    cmd = [exe, *args]
    if content_file:
        rel = Path(content_file).name  # lark-cli 只接受 cwd 下的相对路径
        cmd += ["--content", f"@./{rel}"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        sys.exit(r.stderr or r.stdout)
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter")
    ap.add_argument("--update", action="store_true", help="覆盖已映射的飞书文档")
    ap.add_argument("--dry-run", action="store_true", help="只打印 XML")
    ap.add_argument("--title", help="飞书文档标题，默认取一级标题")
    a = ap.parse_args()

    rel = a.chapter.replace("\\", "/")
    md_path = ROOT / rel
    if not md_path.exists():
        sys.exit(f"找不到章节：{rel}")
    md = md_path.read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", md, re.M)
    title = a.title or (m.group(1).strip() + " - EtaTrade 用户使用手册" if m else md_path.stem)

    xml = md_to_xml(md, rel, title)
    if a.dry_run:
        print(xml)
        return

    entries = load_map()
    e = entries.get(rel)
    tmp = ROOT / "_feishu_push.xml"
    tmp.write_text(xml, encoding="utf-8")
    try:
        if a.update:
            if not e:
                sys.exit("feishu-map.yaml 中没有该章节的映射，先不带 --update 新建")
            res = cli("docs", "+update", "--doc", e["feishu_token"], "--command", "overwrite", content_file=tmp)
            e["revision"] = res["data"]["document"]["revision_id"]
            print(f"[UPDATE] {rel} → 飞书修订号 {e['revision']}")
        else:
            if e:
                sys.exit("该章节已有飞书映射，要覆盖请加 --update（先 feishu-pull 保存飞书侧修改）")
            res = cli("docs", "+create", "--parent-position", "my_library", content_file=tmp)
            doc = res["data"]["document"]
            entries[rel] = {
                "path": rel,
                "feishu_token": doc["document_id"],
                "revision": doc["revision_id"],
            }
            # 图片映射：按 XML 中出现顺序对应 new_blocks
            img_rels = re.findall(r'<img path="@\./([^"]+)"', xml)
            blocks = [b for b in res["data"].get("new_blocks", []) if b.get("block_type") == "image"]
            entries[rel]["images"] = {k: v for k, v in zip(img_rels, [b["block_token"] for b in blocks])}
            print(f"[CREATE] {rel} → {doc['url']}")
        save_map(entries)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

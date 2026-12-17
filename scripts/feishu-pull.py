#!/usr/bin/env python3
"""飞书收稿：把飞书内部工作稿拉回 Git 章节。

用法：
    python scripts/feishu-pull.py books/etatrade/chapters/login.md
    python scripts/feishu-pull.py --all            # 按 publishing/feishu-map.yaml 全部收稿

流程：
    1. 从 publishing/feishu-map.yaml 查找该章节对应的飞书文档 token
    2. lark-cli docs +fetch 拉取 Markdown
    3. 规范化：去掉飞书标题行、图片 URL 还原为本地路径
    4. 与 Git 原稿对比，有差异则覆盖并更新修订号
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "publishing" / "feishu-map.yaml"


def load_map():
    if not MAP.exists():
        return {}
    data = yaml.safe_load(MAP.read_text(encoding="utf-8")) or {}
    return {d["path"]: d for d in data.get("documents", [])}


def save_map(entries):
    MAP.write_text(yaml.safe_dump({"documents": list(entries.values())}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def fetch(token):
    cli = shutil.which("lark-cli")
    if not cli:
        sys.exit("找不到 lark-cli，请先安装：npm install -g @larksuite/cli")
    cmd = [cli, "docs", "+fetch", "--doc", token, "--doc-format", "markdown"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"fetch 失败：{r.stderr or r.stdout}")
    out = json.loads(r.stdout)
    if not out.get("ok"):
        sys.exit(f"fetch 失败：{out}")
    return out["data"]["document"]


def normalize(md, image_map):
    """飞书 Markdown → 仓库 Markdown。"""
    # 去掉 <title> 行
    md = re.sub(r"^<title>.*?</title>\s*", "", md, flags=re.S)
    # 飞书图片 URL 还原为本地路径
    def img(m):
        url = m.group(2)
        for token, local in image_map.items():
            if token in url:
                return f"![{m.group(1)}]({local})"
        return m.group(0)
    md = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", img, md)
    md = md.replace("\r\n", "\n").rstrip() + "\n"
    return md


def main():
    args = sys.argv[1:]
    entries = load_map()
    if not entries:
        sys.exit("feishu-map.yaml 中没有映射记录")
    targets = list(entries) if "--all" in args else [a for a in args if not a.startswith("-")]
    if not targets:
        sys.exit(__doc__)
    for rel in targets:
        e = entries.get(rel)
        if not e:
            print(f"[SKIP] {rel} 没有飞书映射")
            continue
        doc = fetch(e["feishu_token"])
        image_map = {v: k for k, v in (e.get("images") or {}).items()}
        new = normalize(doc["content"], image_map)
        target = ROOT / rel
        old = target.read_text(encoding="utf-8") if target.exists() else ""
        if new == old:
            print(f"[SAME] {rel} 与飞书一致（修订号 {doc['revision_id']}）")
            continue
        target.write_text(new, encoding="utf-8")
        e["revision"] = doc["revision_id"]
        print(f"[PULL] {rel} 已更新（修订号 {doc['revision_id']}）")
    save_map(entries)


if __name__ == "__main__":
    main()

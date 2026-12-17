#!/usr/bin/env python3
"""飞书同步：检查飞书更新 → 收稿到 Git 工作区；确认后回写飞书。

用法：
    python scripts/sync-feishu.py            # 检查所有已映射章节，有更新则收稿到工作区
    python scripts/sync-feishu.py --check    # 只检查有没有更新，不写任何东西
    python scripts/sync-feishu.py --writeback  # 用当前 Git 原稿覆盖飞书工作稿（先收稿、看 diff、提交后再做）

流程：
    1. 读 publishing/feishu-map.yaml，逐章对比飞书修订号
    2. 有变化的章节：拉取 → 规范化 → 覆盖 Git 工作区章节 → 更新修订号
    3. 人工审查 git diff；格式被飞书弄乱的章节，用 git checkout 回退
    4. 确认无误后提交推送
    5. 执行 --writeback，让飞书工作稿与 Git 一致，同事下次在最新版本上改

注意：--writeback 会覆盖飞书侧未收稿的内容，务必先完成收稿和提交。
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


def lark(*args, content_file=None):
    exe = shutil.which("lark-cli")
    if not exe:
        sys.exit("找不到 lark-cli")
    cmd = [exe, *args]
    if content_file:
        cmd += ["--content", f"@./{Path(content_file).name}"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"lark-cli 失败：{r.stderr or r.stdout}")
    out = json.loads(r.stdout)
    if not out.get("ok"):
        sys.exit(f"lark-cli 失败：{out}")
    return out["data"]


def load_map():
    data = yaml.safe_load(MAP.read_text(encoding="utf-8")) or {}
    return {d["path"]: d for d in data.get("documents", [])}


def save_map(entries):
    write_lf(MAP, yaml.safe_dump({"documents": list(entries.values())}, allow_unicode=True, sort_keys=False))


def write_lf(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace("\r\n", "\n"))


def normalize(md, image_map):
    """飞书 Markdown → 仓库 Markdown（与 feishu-pull.py 保持一致）。"""
    md = re.sub(r"^<title>.*?</title>\s*", "", md, flags=re.S)
    def img(m):
        for token, local in image_map.items():
            if token in m.group(2):
                return f"![{m.group(1)}]({local})"
        return m.group(0)
    md = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", img, md)
    return md.replace("\r\n", "\n").rstrip() + "\n"


def md_to_xml(rel):
    """调用 feishu-push.py 的 --dry-run 拿到 XML，避免重复实现。"""
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "feishu-push.py"), rel, "--dry-run"],
                       capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"生成 XML 失败：{r.stderr or r.stdout}")
    return r.stdout


def do_writeback(rel, e):
    tmp = ROOT / "_feishu_push.xml"
    write_lf(tmp, md_to_xml(rel))
    try:
        res = lark("docs", "+update", "--doc", e["feishu_token"], "--command", "overwrite", content_file=tmp)
        e["revision"] = res["document"]["revision_id"]
        print(f"[PUSH] {rel} 已回写飞书（修订号 {e['revision']}）")
    finally:
        tmp.unlink(missing_ok=True)


def main():
    args = sys.argv[1:]
    check_only = "--check" in args
    writeback = "--writeback" in args
    entries = load_map()
    if not entries:
        sys.exit("feishu-map.yaml 中没有映射记录")

    # ---- 回写模式：用 Git 原稿覆盖飞书 ----
    if writeback:
        targets = [a for a in args if not a.startswith("-")] or list(entries)
        for rel in targets:
            e = entries.get(rel)
            if not e:
                print(f"[SKIP] {rel} 没有飞书映射")
                continue
            do_writeback(rel, e)
        save_map(entries)
        print("\n回写完成，映射表修订号已更新，请一并提交。")
        return

    # ---- 检查 / 收稿模式 ----
    changed = []
    for rel, e in entries.items():
        d = lark("docs", "+fetch", "--doc", e["feishu_token"], "--doc-format", "markdown")
        rev, content = d["document"]["revision_id"], d["document"]["content"]
        if rev != e.get("revision"):
            changed.append((rel, e, rev, content))
            print(f"[NEW]  {rel}  修订号 {e.get('revision')} → {rev}")
        else:
            print(f"[SAME] {rel}  修订号 {rev}")

    if not changed:
        print("\n飞书没有更新。")
        return
    if check_only:
        print(f"\n共 {len(changed)} 章有更新，去掉 --check 运行即可收稿。")
        return

    for rel, e, rev, content in changed:
        image_map = {v: k for k, v in (e.get("images") or {}).items()}
        write_lf(ROOT / rel, normalize(content, image_map))
        e["revision"] = rev
        print(f"[PULL] {rel} 已收稿到工作区（修订号 {rev}）")
    save_map(entries)

    print("\n请审查 diff：git diff")
    print("  - 格式被飞书弄乱的章节：git checkout -- <文件>，并把 feishu-map.yaml 里该章 revision 改回原值")
    print("  - 确认无误：git add -A && git commit && git push")
    print("  - 提交后：python scripts/sync-feishu.py --writeback [章节路径]")


if __name__ == "__main__":
    main()

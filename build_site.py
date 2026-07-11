#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""content/ を全109 HTML + 参照ローカル資産で作り直す。相対パス構造は EDU 基準で保持。"""
import os, re, sys, shutil, pathlib, urllib.parse

EDU = pathlib.Path("/Users/kosei/edu")
ROOT = pathlib.Path(__file__).parent
CONTENT = ROOT / "content"
MANIFEST = ROOT / ".manifest.txt"

REF_RE = re.compile(r'(?:src|href)\s*=\s*"([^"]+)"', re.I)

def local_refs(text):
    for m in REF_RE.finditer(text):
        u = m.group(1).strip()
        if not u or u.startswith(("http://","https://","data:","#","mailto:","javascript:")):
            continue
        u = u.split("#")[0].split("?")[0]
        if u:
            yield urllib.parse.unquote(u)

html_rels = sorted(
    str(p.relative_to(EDU))
    for base in ("2026-spr", "2026spr-cls-mg")
    for p in (EDU / base).rglob("*.html")
)

# content/ 作り直し
if CONTENT.exists():
    shutil.rmtree(CONTENT)
CONTENT.mkdir(parents=True)

def copy_into(rel):
    src = EDU / rel
    dst = CONTENT / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

assets = set()
for rel in html_rels:
    copy_into(rel)
    text = (EDU / rel).read_text(encoding="utf-8", errors="ignore")
    for ref in local_refs(text):
        target = (EDU / rel).parent.joinpath(ref).resolve()
        try:
            arel = str(target.relative_to(EDU))
        except ValueError:
            continue
        if target.is_file() and not arel.endswith(".html"):
            assets.add(arel)

for arel in sorted(assets):
    copy_into(arel)

MANIFEST.write_text("\n".join(html_rels) + "\n", encoding="utf-8")

# サイズ集計
total = sum(f.stat().st_size for f in CONTENT.rglob("*") if f.is_file())
print(f"HTML: {len(html_rels)} 件 / 画像等資産: {len(assets)} 件")
print(f"content/ 合計: {total/1024/1024:.1f} MB")

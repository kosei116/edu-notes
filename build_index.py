#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""edu-pages 用インデックス生成。content/ 以下の安全HTMLを科目別に一覧化する。"""
import os, re, html, pathlib

ROOT = pathlib.Path(__file__).parent
CONTENT = ROOT / "content"
MANIFEST = ROOT / ".manifest.txt"

# 科目表示名 (フォルダ名 -> 見出し)
SUBJECT_ORDER = [
    "量子力学", "統計熱力学", "確率統計", "数値解析",
    "回路理論", "生理学", "生物有機化学", "基礎実験",
]

def get_title(fp: pathlib.Path, fallback: str) -> str:
    try:
        txt = fp.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return fallback
    m = re.search(r"<title[^>]*>(.*?)</title>", txt, re.I | re.S)
    if m:
        t = re.sub(r"\s+", " ", m.group(1)).strip()
        if t:
            return t
    return fallback

def subject_of(rel: str) -> str:
    parts = rel.split("/")
    if parts[0] == "2026-spr" and len(parts) > 1:
        return parts[1]
    return "その他"

# manifest 読み込み
rels = [l.strip() for l in MANIFEST.read_text().splitlines() if l.strip()]

groups: dict[str, list] = {}
for rel in rels:
    subj = subject_of(rel)
    fp = CONTENT / rel
    fname = os.path.basename(rel)
    title = get_title(fp, fname[:-5] if fname.endswith(".html") else fname)
    href = "content/" + rel
    groups.setdefault(subj, []).append((title, href, rel))

# 並び順: 既定の科目順 → それ以外
ordered = [s for s in SUBJECT_ORDER if s in groups]
ordered += sorted(s for s in groups if s not in SUBJECT_ORDER)

total = sum(len(v) for v in groups.values())

def esc(s): return html.escape(s, quote=True)

cards = []
for subj in ordered:
    items = sorted(groups[subj], key=lambda x: x[2])
    lis = "\n".join(
        f'      <li><a href="{esc(href)}">{esc(title)}</a></li>'
        for title, href, _ in items
    )
    cards.append(f"""    <section class="subject">
      <h2>{esc(subj)} <span class="count">{len(items)}</span></h2>
      <ul>
{lis}
      </ul>
    </section>""")

page = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>講義ノート</title>
<style>
  :root {{
    --bg: #fbfbfd; --fg: #1d1d1f; --muted: #6e6e73;
    --card: #ffffff; --border: #e5e5ea; --accent: #0066cc; --chip: #f0f0f5;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg: #0d0d0f; --fg: #f2f2f7; --muted: #9a9aa2;
      --card: #1a1a1d; --border: #2c2c30; --accent: #4ea3ff; --chip: #2a2a2f;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: var(--bg); color: var(--fg);
    font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Yu Gothic", sans-serif;
    line-height: 1.6; padding: 2rem 1rem 4rem;
  }}
  .wrap {{ max-width: 900px; margin: 0 auto; }}
  header h1 {{ font-size: 1.7rem; margin: 0 0 .3rem; }}
  header p {{ color: var(--muted); margin: 0 0 2rem; font-size: .92rem; }}
  .subject {{
    background: var(--card); border: 1px solid var(--border);
    border-radius: 14px; padding: 1.1rem 1.3rem; margin-bottom: 1.1rem;
  }}
  .subject h2 {{
    font-size: 1.15rem; margin: 0 0 .7rem; display: flex; align-items: center; gap: .6rem;
  }}
  .count {{
    font-size: .72rem; font-weight: 600; color: var(--muted);
    background: var(--chip); border-radius: 999px; padding: .1rem .6rem;
  }}
  ul {{ list-style: none; margin: 0; padding: 0; display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: .35rem .9rem; }}
  li a {{
    color: var(--accent); text-decoration: none; font-size: .93rem;
    display: block; padding: .3rem .1rem; border-bottom: 1px solid transparent;
  }}
  li a:hover {{ text-decoration: underline; }}
  footer {{ color: var(--muted); font-size: .8rem; margin-top: 2.5rem; text-align: center; }}
</style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>講義ノート</h1>
      <p>2026年春学期 / 解説・演習ノート {total} 件（数式は MathJax で表示）</p>
    </header>
{chr(10).join(cards)}
    <footer>個人の学習用ノート。掲載した講義スライドは担当教員の許可を得て使用。</footer>
  </div>
</body>
</html>
"""

(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"index.html 生成完了: {total} 件 / {len(ordered)} 科目")

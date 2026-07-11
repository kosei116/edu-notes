# 講義ノート (2026 春学期)

個人の学習用に作成した解説・演習ノートを GitHub Pages で公開するための静的サイト。

- `index.html` … 科目別の目次（トップページ）
- `content/` … 各ノート本体（HTML）。数式は MathJax（CDN）で表示
- `.nojekyll` … GitHub Pages の Jekyll 処理を無効化（日本語ファイル名・`_` 始まりをそのまま配信）

## 含めていないもの

講義スライド・PDF・実験データなど**第三者の著作物は含めていない**。
画像を埋め込んでいたノート（スライド切り抜きを含むもの）は公開対象から除外済み。

## ローカル確認

```
python3 -m http.server -d . 8000   # → http://localhost:8000
```

## 目次の再生成

`content/` を更新したら:

```
python3 build_index.py
```

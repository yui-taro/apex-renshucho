# Apex 練習帳

Salesforce / Apex の練習問題サイト。`index.html` 1ファイルで、問題データは `<script id="content">` の JSON に入っている。
正本は claude.ai の Artifact「Apex 練習帳」で、`index.html` はその公開版のコピー。

## 問題を作る・作り直すとき（必ず守る）

- 先に `docs/problem-design.md` を読み、その手順で作る
- 要点：**レベルのゴールを先に決める（3〜5個）→ 1レベル6問 → 1問 = 大事なこと1つ、メソッドは1〜2個**。問題数を減らすために1問へ詰め込まない
- 公開前に `python3 tools/check_problems.py <html>` を通す
- 作り直した問題には新しい ID を付ける（古い ID には学習者の記録が残っている）

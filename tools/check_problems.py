#!/usr/bin/env python3
"""Apex 練習帳の問題データが「問題の作り方」(docs/problem-design.md) を守っているか確かめる。

使い方:
    python3 tools/check_problems.py            # リポジトリの index.html を調べる
    python3 tools/check_problems.py path.html  # 別の HTML を調べる

ゴール（level.goals）があるレベルを「作り直し済み」とみなし、ルールを厳しく確かめる。
まだ goals がないレベルは「未作り直し」として一覧に出すだけ。
エラーが1つでもあれば終了コード 1。
"""
import json
import re
import sys
from pathlib import Path

PROBLEMS_PER_LEVEL = 6      # 1レベルの問題数（setup = 環境準備 は数えない）
GOALS_MIN, GOALS_MAX = 3, 5  # レベルのゴールの数
METHODS_MAX = 2             # 1問で作るメソッドの数（「使う名前」の表）


def load(path):
    html = Path(path).read_text(encoding='utf-8')
    m = re.search(r'<script id="content" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        sys.exit('index.html に <script id="content"> が見つからない')
    return json.loads(m.group(1))


def count_methods(question):
    """「使う名前」の表で、種類が「メソッド」の行を数える（クラス・コンストラクタ・変数は数えない）。"""
    m = re.search(r'#+ 使う名前\n(.*?)(?:\n#|\Z)', question, re.S)
    if not m:
        return 0
    rows = [r for r in m.group(1).splitlines() if r.startswith('|') and not set(r) <= set('|-: ')]
    return sum(1 for r in rows[1:] if 'メソッド' in r.split('|')[-2])


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'index.html'
    data = load(path)
    errors, todo = [], []
    problems = data['problems']
    by_id = {}
    for p in problems:
        if p['id'] in by_id:
            errors.append(f"{p['id']}: id が重複している")
        by_id[p['id']] = p

    for level in data['levels']:
        n = level['level']
        planned = [e for e in level.get('planned', []) if e['type'] != 'setup']
        goals = level.get('goals') or []
        if not goals:
            todo.append(f"Lv{n} {level['theme']}: 未作り直し（予定 {len(planned)} 問、goals なし）")
            continue
        tag = f"Lv{n}"
        if not GOALS_MIN <= len(goals) <= GOALS_MAX:
            errors.append(f"{tag}: ゴールは {GOALS_MIN}〜{GOALS_MAX} 個にする（今 {len(goals)} 個）")
        if not level.get('cut'):
            errors.append(f"{tag}: 「このレベルでやらないこと」(cut) を書く")
        if len(planned) != PROBLEMS_PER_LEVEL:
            errors.append(f"{tag}: 問題は {PROBLEMS_PER_LEVEL} 問にする（今 {len(planned)} 問）")
        projects = [e for e in planned if e['type'] == 'project']
        if len(projects) != 1 or planned[-1]['type'] != 'project':
            errors.append(f"{tag}: 総合問題（project）は1問だけ、最後に置く")
        covered = set()
        for e in planned:
            p = by_id.get(e['id'])
            if not p:
                errors.append(f"{tag}: {e['id']} が planned にあるのに問題データがない")
                continue
            if p['level'] != n:
                errors.append(f"{p['id']}: level が {p['level']} になっている")
            if not p.get('focus'):
                errors.append(f"{p['id']}: focus（この問題で身につけること）を1文で書く")
            g = p.get('goal') or []
            if not g:
                errors.append(f"{p['id']}: goal（どのゴールのための問題か）を番号で書く")
            for i in g:
                if not 1 <= i <= len(goals):
                    errors.append(f"{p['id']}: goal {i} はレベルのゴールにない")
            covered.update(g)
            if p['type'] != 'project' and len(g) > 1:
                errors.append(f"{p['id']}: 総合問題以外は、ゴール1つに絞る")
            methods = count_methods(p.get('question', ''))
            if methods > METHODS_MAX:
                errors.append(f"{p['id']}: 作るメソッドは {METHODS_MAX} 個まで（今 {methods} 個）。分けるか、ゴールに関係ないものを削る")
            if '機能3' in p.get('question', ''):
                errors.append(f"{p['id']}: 「機能1〜n」で詰め込んでいないか見直す")
        for i in range(1, len(goals) + 1):
            if i not in covered:
                errors.append(f"{tag}: ゴール {i}「{goals[i - 1]}」を身につける問題がない")
        extra = [p['id'] for p in problems if p['level'] == n and p['id'] not in {e['id'] for e in level['planned']}
                 and not p['id'].startswith('G-') and p.get('source') != 'generated']
        if extra:
            errors.append(f"{tag}: planned にない問題がある: {', '.join(extra)}")

    for line in todo:
        print('・' + line)
    if errors:
        print(f"\nエラー {len(errors)} 件")
        for line in errors:
            print('✕ ' + line)
        sys.exit(1)
    print('\n作り直し済みのレベルは、すべてルールどおり')


if __name__ == '__main__':
    main()

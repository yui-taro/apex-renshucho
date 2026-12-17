#!/usr/bin/env python3
"""標準機能 練習帳の index.html を作り、問題の作り方のルールを確かめる。

使い方:
    python3 build.py            # index.html を作る（ルール違反があれば作らずに終了コード 1）

ルール（Apex 練習帳の docs/problem-design.md と同じ考え方）:
- レベルのゴールは 3〜5 個。cut（やらないこと）を書く
- 1レベル 6 問（setup は数えない）。最後の1問が総合問題（project）
- 問題には focus（身につけること1文）と goal（ゴールの番号）。総合問題以外はゴール1つ
- まだ本文のない問題は「準備中」として一覧に出すだけ（エラーにしない）
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from content_levels import LEVELS, SKILLS, TRAILHEAD  # noqa: E402
import content_problems_lv1  # noqa: E402
import content_problems_lv5  # noqa: E402
import content_problems_lv6  # noqa: E402

PROBLEM_MODULES = [content_problems_lv1, content_problems_lv5, content_problems_lv6]
PROBLEMS_PER_LEVEL = 6
GOALS_MIN, GOALS_MAX = 3, 5


def build_content():
    problems = [p for m in PROBLEM_MODULES for p in m.PROBLEMS]
    levels = []
    for lv in LEVELS:
        level = {k: v for k, v in lv.items() if k != 'planned'}
        level['planned'] = [
            {'id': i, 'title': t, 'type': ty, 'skillsText': '', 'environment': env}
            for (i, t, ty, env) in lv['planned']
        ]
        levels.append(level)
    skills = [{'id': i, 'group': g, 'area': g, 'name': n, 'requirement': '必須', 'file': ''} for (g, i, n) in SKILLS]
    return {
        'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'levels': levels,
        'problems': problems,
        'skills': skills,
        'trailhead': TRAILHEAD,
        'learned': [],
        'naming': [],
        'namingTips': '',
    }


def check(content):
    errors, todo = [], []
    by_id = {}
    skill_ids = {s['id'] for s in content['skills']}
    for p in content['problems']:
        if p['id'] in by_id:
            errors.append(f"{p['id']}: id が重複している")
        by_id[p['id']] = p
        for s in p['skills']:
            if s not in skill_ids:
                errors.append(f"{p['id']}: スキル {s} がない")
        for key in ('title', 'level', 'type', 'difficulty', 'minutes', 'environment', 'question', 'answer'):
            if key not in p:
                errors.append(f"{p['id']}: {key} がない")
    for level in content['levels']:
        n, tag = level['level'], f"Lv{level['level']}"
        goals = level.get('goals') or []
        planned = [e for e in level['planned'] if e['type'] != 'setup']
        if not GOALS_MIN <= len(goals) <= GOALS_MAX:
            errors.append(f"{tag}: ゴールは {GOALS_MIN}〜{GOALS_MAX} 個（今 {len(goals)} 個）")
        if not level.get('cut'):
            errors.append(f"{tag}: cut（やらないこと）を書く")
        if len(planned) != PROBLEMS_PER_LEVEL:
            errors.append(f"{tag}: 問題は {PROBLEMS_PER_LEVEL} 問（今 {len(planned)} 問）")
        if [e['type'] for e in planned].count('project') != 1 or planned[-1]['type'] != 'project':
            errors.append(f"{tag}: 総合問題は1問だけ、最後に置く")
        covered, written = set(), 0
        for e in level['planned']:
            p = by_id.get(e['id'])
            if not p:
                continue
            written += 1
            if p['title'] != e['title'] or p['type'] != e['type']:
                errors.append(f"{p['id']}: planned と題名・種類がちがう")
            if p['level'] != n:
                errors.append(f"{p['id']}: level が {p['level']}")
            if p['type'] == 'setup':
                continue
            if not p.get('focus'):
                errors.append(f"{p['id']}: focus を書く")
            g = p.get('goal') or []
            if not g or any(not 1 <= i <= len(goals) for i in g):
                errors.append(f"{p['id']}: goal の番号がおかしい {g}")
            if p['type'] != 'project' and len(g) > 1:
                errors.append(f"{p['id']}: 総合問題以外はゴール1つ")
            covered.update(g)
        if written < len(level['planned']):
            todo.append(f"{tag} {level['theme']}: 本文 {written} / {len(level['planned'])} 問（残りは準備中）")
        else:
            for i in range(1, len(goals) + 1):
                if i not in covered:
                    errors.append(f"{tag}: ゴール {i} の問題がない")
    known = {e['id'] for lv in content['levels'] for e in lv['planned']}
    for p in content['problems']:
        if p['id'] not in known:
            errors.append(f"{p['id']}: どのレベルの planned にもない")
    return errors, todo


def main():
    content = build_content()
    errors, todo = check(content)
    for line in todo:
        print('・' + line)
    if errors:
        print(f'\nエラー {len(errors)} 件')
        for line in errors:
            print('✕ ' + line)
        sys.exit(1)
    data = json.dumps(content, ensure_ascii=False).replace('</', '<\\/')
    head = (HERE / 'app-head.html').read_text(encoding='utf-8')
    tail = (HERE / 'app-tail.html').read_text(encoding='utf-8')
    html = head + '<script id="content" type="application/json">' + data + '</script>' + tail
    (HERE / 'index.html').write_text(html, encoding='utf-8')
    print(f"\nindex.html を作った（{len(html.encode('utf-8')) // 1024} KB、問題 {len(content['problems'])} 問）")


if __name__ == '__main__':
    main()

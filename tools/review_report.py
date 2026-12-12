#!/usr/bin/env python3
"""人の確認の結果を集計する。品質管理の仕組みそのものを評価するための指標

    python3 tools/review_report.py [--queue]      --queue で最初の50問（queue）だけ

出すもの
  1. 確認にかかった総時間（と1問あたり）
  2. 問題文に修正が要った割合            statement・figure のどれかが「問題あり」
  3. 解答・解説に修正が要った割合        answer・units・solution・clarity
  4. 概念・能力・誤概念リンクに修正が要った割合   links
  5. 自動採点に疑義があった割合          grading・tolerance（採点の指定がある問題のうち）
  6. 判断に迷い、確認基準の変更が要った割合   履歴の criteria
  ほかに：物理的妥当性・難易度・権利の「問題あり」、優先度の段ごとの修正の割合（選び方の見直しに使う）、
  2人以上が確認した問題での項目ごとの一致率（確認基準の妥当性の目安）

「修正が要った」は、その問題のどれかの確認で「問題あり」になったこと（あとで直して確認済みになったものも数える）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_lib import load_problems  # noqa: E402
import review_lib as RV  # noqa: E402

METRICS = [
    ('問題文に修正が要った', ['statement', 'figure'], False),
    ('解答・解説に修正が要った', ['answer', 'units', 'solution', 'clarity'], False),
    ('概念・能力・誤概念リンクに修正が要った', ['links'], False),
    ('自動採点に疑義があった', ['grading', 'tolerance'], True),
]
EXTRA = [('物理的妥当性に問題があった', ['physics']), ('難易度の見直しが要った', ['level']), ('権利の確認で問題があった', ['rights'])]
TIERS = {1: '採点の誤りの疑い', 2: '複雑な数式・単位', 3: 'シミュレーション連携', 4: '誤概念連携', 5: '予測連携', 6: 'その他'}


def reviewed_entries(it):
    """確認として数える履歴（どれかの項目に印があるもの）"""
    return [h for h in it.get('history', []) if any(v in (True, False) for k, v in (h.get('checks') or {}).items() if k in RV.CHECK_IDS)]


def flagged(it, keys):
    return any((h.get('checks') or {}).get(k) is False for h in reviewed_entries(it) for k in keys)


def agreement(items):
    """2人以上が確認した問題：それぞれの最後の確認の印を項目ごとに比べる"""
    same = diff = 0
    per = {k: [0, 0] for k in RV.CHECK_IDS}
    pairs = []
    for pid, it in items.items():
        last = {}
        for h in reviewed_entries(it):
            if h.get('reviewer'):
                last[h['reviewer']] = h['checks']
        if len(last) < 2:
            continue
        rs = sorted(last)
        a, b = last[rs[0]], last[rs[1]]
        for k in RV.CHECK_IDS:
            if a.get(k) in (True, False) and b.get(k) in (True, False):
                if a[k] == b[k]:
                    same += 1; per[k][0] += 1
                else:
                    diff += 1; per[k][1] += 1; pairs.append(f'{pid} {k}：{rs[0]}={a[k]} / {rs[1]}={b[k]}')
    return same, diff, per, pairs


def report(led, probs, only_queue=False):
    ids = [q['id'] for q in led.get('queue', [])] if only_queue else list(led['items'])
    items = {i: led['items'][i] for i in ids if i in led['items'] and reviewed_entries(led['items'][i])}
    lines = []
    n = len(items)
    lines.append(f'確認した問題：{n}問' + ('（最初の50問のうち）' if only_queue else ''))
    if not n:
        lines.append('まだ確認した問題がありません。確認の画面（python3 tools/review_server.py）で記入すると、ここに指標が出ます。')
        return '\n'.join(lines)
    mins = [h['minutes'] for it in items.values() for h in reviewed_entries(it) if h.get('minutes')]
    lines.append(f'1. 確認にかかった総時間：{sum(mins):.0f}分（時間を記録した確認 {len(mins)}回、1回あたり {sum(mins) / len(mins):.1f}分）' if mins else '1. 確認にかかった時間：記録なし')
    graded = {i for i in items if any('grading' in x for x in probs.get(i, {}).get('answer', {}).get('parts', []))}
    for k, (label, keys, only_graded) in enumerate(METRICS, start=2):
        pool = [i for i in items if (i in graded or not only_graded)]
        c = sum(1 for i in pool if flagged(items[i], keys))
        lines.append(f'{k}. {label}：{c} / {len(pool)}問（{c / len(pool):.0%}）' if pool else f'{k}. {label}：対象なし')
    crit = [(i, h) for i, it in items.items() for h in reviewed_entries(it) if h.get('criteria')]
    cp = len({i for i, _ in crit})
    lines.append(f'6. 判断に迷い、確認基準の変更が要った：{cp} / {n}問（{cp / n:.0%}）')
    for i, h in crit[:20]:
        lines.append(f'     {i}：{h.get("criteriaNote") or "（理由なし）"}')
    lines.append('ほか')
    for label, keys in EXTRA:
        c = sum(1 for i in items if flagged(items[i], keys))
        lines.append(f'   {label}：{c} / {n}問（{c / n:.0%}）')
    tiers = {}
    for q in led.get('queue', []):
        if q['id'] in items:
            t = tiers.setdefault(q['tier'], [0, 0])
            t[0] += 1
            t[1] += any(flagged(items[q['id']], [k]) for k in RV.CHECK_IDS)
    if tiers:
        lines.append('優先度の段ごと（どれかの項目で修正が要った割合。選び方の見直しに使う）')
        for t, (d, f) in sorted(tiers.items()):
            lines.append(f'   段{t} {TIERS[t]}：{f} / {d}問（{f / d:.0%}）')
    same, diff, per, pairs = agreement(items)
    if same + diff:
        lines.append(f'確認者どうしの一致率：{same / (same + diff):.0%}（{same + diff}項目）。一致しにくい項目は基準の書き方を見直す')
        for k, (a, b) in per.items():
            if a + b:
                lines.append(f'   {k}：{a / (a + b):.0%}（{a + b}）')
        lines += ['   ' + x for x in pairs[:20]]
    else:
        lines.append('確認者どうしの一致率：2人以上が確認した問題がまだありません（確認済みの一部を別の人が確認すると出ます）')
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--queue', action='store_true')
    a = ap.parse_args()
    probs = {p['id']: p for _, p in load_problems()}
    print(report(RV.load(), probs, a.queue))


if __name__ == '__main__':
    main()

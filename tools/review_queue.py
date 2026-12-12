#!/usr/bin/env python3
"""最初に人が確認する問題を選ぶ（v0.7.1）

    python3 tools/review_queue.py [--n 50] [--disputes 判定がおかしい.csv] [--write]

優先順（ブリーフの順）：
  1. 採点の誤りが疑われる   …「判定がおかしい？」の記録（--disputes のCSV）、自分の答えが正解にならない欄、
                            有効数字の指定があるのに答えの桁が決まらない欄（整数の答え・複数の桁数の指定）
  2. 複雑な数式・単位        … 接頭語・組立単位・指数表記の答え、文字が3つ以上・関数を含む式
  3. シミュレーション連携
  4. 誤概念連携
  5. 予測連携
  6. その他
同じ段の中は、自動採点の欄が多い（採点の影響が大きい）→ レベルが低い（解く人が多い）→ ID の順。
各段から少なくとも数問は入るように、上の段で埋まりきらないぶんを下の段に回す。

--write で content/reviews.json の queue を書き、選んだ問題を「未確認」で台帳に登録する（状態は変えない）。
最初の50問の確認が済んだら、--report で段ごとに見つかった問題の割合を出し、選び方を見直す。
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_lib import ROOT, load_problems  # noqa: E402
import review_lib as RV  # noqa: E402

TIERS = {1: '採点の誤りの疑い', 2: '複雑な数式・単位', 3: 'シミュレーション連携', 4: '誤概念連携', 5: '予測連携', 6: 'その他'}
PREFIX_UNIT = re.compile(r'\[(?:[GMkcmμunp](?:m|g|s|A|V|W|J|N|Hz|Pa|F|C|T|Ω|eV|L|Wh)|[^\]]*[·/^][^\]]*)\]')
SCI = re.compile(r'\*10\^|e[-+]?\d')


def grading_flags():
    """採点エンジンで、自分の答えが正解にならない欄（tools/check_grading.mjs の結果）"""
    try:
        out = subprocess.run(['node', str(ROOT / 'tools' / 'check_grading.mjs')], capture_output=True, text=True, timeout=600).stdout
    except Exception:
        return {}
    flags = {}
    for line in out.splitlines():
        m = re.match(r'\s+([A-Z]{3}-[A-Z]{3}-\d{3})', line)
        if m:
            flags.setdefault(m.group(1), []).append(line.strip())
    return flags


def disputes(path):
    if not path:
        return {}
    d = {}
    with open(path, encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            pid = row.get('問題ID') or row.get('id') or row.get('p')
            if pid:
                d[pid] = d.get(pid, 0) + 1
    return d


def classify(p, gflags, disp):
    reasons, tier = [], 6
    parts = [x for x in p['answer']['parts'] if 'grading' in x]
    st = json.dumps(p['statement'], ensure_ascii=False)
    gtxt = ' ; '.join(x['grading'] for x in parts)
    sig = re.findall(r'有効数字\s*([1-9１-９])\s*桁', st)
    if disp.get(p['id']):
        reasons.append(f'「判定がおかしい？」{disp[p["id"]]}件'); tier = 1
    if gflags.get(p['id']):
        reasons.append('自分の答えが正解にならない欄がある'); tier = 1
    if '有効数字' in st and parts and (len(set(sig)) > 1 or (not sig and re.search(r'(?<![\d.])\d+(?![\d.])\s*\[', gtxt))):
        reasons.append('有効数字の指定があり、答えの桁数が1通りに決まらない'); tier = min(tier, 1)
    if PREFIX_UNIT.search(gtxt) or SCI.search(gtxt):
        reasons.append('接頭語・組立単位・指数表記の答え'); tier = min(tier, 2)
    if any(len(set(re.findall(r'[A-Za-zα-ωΔ](?:_\w+)?', re.sub(r'\[[^\]]*\]|sqrt|sin|cos|tan|log|exp|pi', '', x['grading'])))) >= 3 or re.search(r'sin|cos|tan|log|exp', x['grading']) for x in parts):
        reasons.append('文字が3つ以上・関数を含む式'); tier = min(tier, 2)
    if p.get('simulation'):
        reasons.append('シミュレーション連携'); tier = min(tier, 3)
    if p.get('misconceptions'):
        reasons.append('誤概念連携'); tier = min(tier, 4)
    if p.get('predict'):
        reasons.append('予測連携'); tier = min(tier, 5)
    return tier, reasons, len(parts)


def select(probs, n, gflags, disp, per_tier_min=3):
    rows = []
    for p in probs:
        if p['quality']['status'] != 'published':
            continue
        tier, reasons, ng = classify(p, gflags, disp)
        rows.append({'id': p['id'], 'tier': tier, 'reasons': reasons, 'graded': ng, 'level': p['level']})
    rows.sort(key=lambda r: (r['tier'], -r['graded'], r['level'], r['id']))
    # 下の段も最低 per_tier_min 問は入れる（確認の結果で段ごとの誤りの割合を比べられるように）
    chosen, seen = [], set()
    for t in TIERS:
        for r in [r for r in rows if r['tier'] == t][:per_tier_min]:
            chosen.append(r); seen.add(r['id'])
    for r in rows:
        if len(chosen) >= n:
            break
        if r['id'] not in seen:
            chosen.append(r); seen.add(r['id'])
    chosen.sort(key=lambda r: (r['tier'], -r['graded'], r['level'], r['id']))
    return chosen[:n], rows


def report(led):
    """確認が済んだ問題について、段ごとに「要修正」になった割合を出す（選び方の見直しに使う）"""
    tiers = {}
    for q in led.get('queue', []):
        it = led['items'].get(q['id'], {})
        st = it.get('state', 'unchecked')
        if st == 'unchecked':
            continue
        t = tiers.setdefault(q['tier'], {'done': 0, 'fix': 0})
        t['done'] += 1
        if st in ('needs_fix', 'fixed', 'recheck') or any(h.get('state') == 'needs_fix' for h in it.get('history', [])):
            t['fix'] += 1
    if not tiers:
        print('まだ確認した問題がありません（選び方の見直しは、確認の結果が出てから）')
    for t, v in sorted(tiers.items()):
        print(f'  段{t} {TIERS[t]}：確認 {v["done"]}問・修正が要った {v["fix"]}問（{v["fix"] / v["done"]:.0%}）')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=50)
    ap.add_argument('--disputes')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    led = RV.load()
    if a.report:
        report(led); return
    probs = load_problems()
    chosen, rows = select([p for _, p in probs], a.n, grading_flags(), disputes(a.disputes))
    cnt = {t: sum(1 for r in rows if r['tier'] == t) for t in TIERS}
    print('段ごとの問題数（公開中）：' + '・'.join(f'{TIERS[t]} {cnt[t]}' for t in TIERS))
    print(f'最初に確認する {len(chosen)} 問：')
    for r in chosen:
        print(f'  {r["id"]}  段{r["tier"]} L{r["level"]} 採点欄{r["graded"]}  {"／".join(r["reasons"]) or "—"}')
    if a.write:
        led['queue'] = [{'id': r['id'], 'tier': r['tier'], 'reasons': r['reasons']} for r in chosen]
        for r in chosen:
            led['items'].setdefault(r['id'], {'state': 'unchecked', 'checks': {}, 'history': []})
        RV.save(led)
        print(f'content/reviews.json に書きました（queue {len(chosen)}件）')


if __name__ == '__main__':
    main()

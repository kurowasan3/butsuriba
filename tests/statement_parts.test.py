#!/usr/bin/env python3
"""設問の取り込み（v0.7.2・Phase 2-0）

1. 設問が小問として取り込まれず、本文ブロックに「\\textbf{A}　の場合に…」の断片として残っている問題が無い（全問）
1b. 答えの欄に別の小問の答え（「　(5) …」）が混ざっていない（全問。人の判断待ちの PENDING を除く）
2. 2026-12-19 に直した4問（PHY-THD-046 を含む）：問題文の小問・答え・解説の (n) の見出しの番号がそろっている
3. その4問は、人が答えを確かめるまで自己採点のまま：answer.parts に grading が無く、data/ に入力用の答え（in）も選択肢も無い
   （自動採点を付けるときは、人の確認のあとで SELF_ONLY から外す）
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from content_lib import load_problems  # noqa: E402

FIXED = {'PHY-THD-046': ['1', '2', '3', '4', '5'], 'PHY-ESF-008': ['1', '2', '3', '4', '5'], 'PHY-MAG-003': ['1', '2', '3', '4', '5', '6', '7'], 'PHY-ACC-001': ['1', '2', '3', '4', '5']}
# 直したのは取り込みの構造（設問の分割・移動）だけで、物理の内容の正しさと、問題管理表の原文との一致は、まだ人が確かめていない
# 人の確認が済むまで自動採点にしない問題。PHY-THD-046・PHY-ESF-008・PHY-ACC-001 は、main に入った
# 「聞かれない小問に採点用の答えを付ける」修正（32dc24e）で採点用の答えが付いたので、それに従って外した（v0.7.4）
SELF_ONLY = {'PHY-MAG-003'}
# 同じ種類の不具合で、直す前に人の判断を待っているもの（直したら外して FIXED に移す）
PENDING = {}
FRAG = re.compile(r'^\s*\\textbf\{\[?(A|B|C|I|II|III|IV)\]?\}\u3000?(の|で)')
ASK = re.compile(r'(求めよ|答えよ|説明せよ|示せ|表せ|何倍か|どうなるか)')
HEAD = re.compile(r'\\textbf\{\((\d+)\)')

fail = []
probs = {p['id']: p for _, p in load_problems()}

for pid, p in probs.items():
    seen = False
    for b in p['statement']['blocks']:
        if b['type'] == 'parts':
            seen = True
        elif b['type'] == 'text' and seen and FRAG.match(b['tex']) and ASK.search(b['tex']):
            fail.append(f'{pid}：小問の後ろの本文に設問の断片が残っている：{b["tex"][:40]}')

# 答えの欄に別の小問の答え（「　(5) …」）が混ざっていない（全問）
for pid, p in probs.items():
    if pid in PENDING:
        continue
    for a in p['answer']['parts']:
        if re.search(r'　\(\d+\) ', a['tex']):
            fail.append(f'{pid}：答え ({a["id"]}) に別の小問の答えが混ざっている')
for pid in PENDING:
    if not any(re.search(r'　\(\d+\) ', a['tex']) for a in probs[pid]['answer']['parts']):
        fail.append(f'{pid}：直っているようなので PENDING から外し、FIXED に移す')

for pid, ids in FIXED.items():
    p = probs[pid]
    st = [it['id'] for b in p['statement']['blocks'] if b['type'] == 'parts' for it in b['items']]
    an = [a['id'] for a in p['answer']['parts']]
    sol = '\n'.join(b.get('tex', '') for b in p['solutions'][0]['blocks'] if b['type'] == 'text')
    hd = HEAD.findall(sol)
    if not (st == an == hd == ids):
        fail.append(f'{pid}：番号がそろっていない 問題文 {st}・答え {an}・解説 {hd}（期待 {ids}）')

choices = json.loads((ROOT / 'content' / 'choices.json').read_text(encoding='utf-8'))
index = json.loads((ROOT / 'data' / 'index.json').read_text(encoding='utf-8'))
entries = {e['id']: e for e in index['problems']}
for pid in sorted(SELF_ONLY):
    if any('grading' in a for a in probs[pid]['answer']['parts']):
        fail.append(f'{pid}：人の確認の前に入力用の答え（grading）が付いている')
    if pid in choices:
        fail.append(f'{pid}：人の確認の前に選択肢がある')
    e = entries.get(pid)
    if e is None:
        fail.append(f'{pid}：data/index.json に無い')
    elif e.get('in') or e.get('ch'):
        fail.append(f'{pid}：data/ で入力・選択して採点する問題になっている')

if fail:
    print('\n'.join(fail))
    sys.exit(1)
print(f'設問の取り込み：全 {len(probs)} 問に断片・答えの混在なし（人の判断待ち {len(PENDING)} 問を除く）、直した {len(FIXED)} 問の番号がそろい、自己採点のまま')

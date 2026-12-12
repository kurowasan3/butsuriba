# 修正前後の 3,650通りの試験を比べ、直ったものを E1〜E4・問題データ（D）に分類する
import json, re, sys
from pathlib import Path
R = Path(__file__).parent
b = json.load(open(R / 'before/grading_probe.json')); a = json.load(open(R / 'after/grading_probe.json'))
def tag(pid, line):
    if 'LaTeX' in line: return 'E3'
    if '/s' in line and pid == 'ATM-RCT-101': return 'E4'
    if '単位の換算' in line: return 'E1'
    if '答えの表記の単位' in line or (pid == 'ATM-RCT-101' and '(2)' in line and 'MeV' in line): return 'D（入力用の答えに単位を追加）'
    if '指数表記' in line and ('→ wrong' in line or '→ unknown' in line): return 'E2'
    return 'その他'
fixed, still, new = {}, [], []
for pid in b:
    bb, aa = set(b[pid]['bad']), set(a.get(pid, {}).get('bad', []))
    for x in bb - aa: fixed.setdefault(tag(pid, x), []).append(f'{pid} {x}')
    for x in bb & aa: still.append(f'{pid} {x}')
    for x in aa - bb: new.append(f'{pid} {x}')
tot = lambda d: sum(v['tried'] for v in d.values())
print(f'試した入力：修正前 {tot(b)}・修正後 {tot(a)}（ATM-RCT-101 (4) に単位が付いて「単位つき」の入力が1つ増えた）')
print(f'期待と違う：修正前 {sum(len(v["bad"]) for v in b.values())} → 修正後 {sum(len(v["bad"]) for v in a.values())}')
for k in sorted(fixed): print(f'  直った［{k}］{len(fixed[k])}件')
print(f'  修正後に新しく期待と違うもの：{len(new)}件'); [print('    ', x) for x in new]
print(f'  残ったもの：{len(still)}件'); [print('    ', x) for x in still]

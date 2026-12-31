#!/usr/bin/env python3
"""解説の拡張ブロックと AI の下書き（tools/xblocks.py・v0.7.2・Phase 2-1）のテスト

1. 後方互換：拡張ブロックの無い今の全問で、解説・問題文の HTML が前の作り方（下の LEGACY）と1文字も違わない
2. 10種のブロックの HTML（小問の印・式の参照・AI の印）
3. 検査：problem.json に AI の下書き・無い小問・無い図・無い式の参照・問題文での解説ブロックを書くと落ちる
4. 下書きを出すかどうか：status・人の確認の状態（確認中・確認済みには出さない）・問題が変わった後
5. 通し：一時的な content の写しに下書きを置いて data を作ると、その問題だけ変わり、problem_hash と台帳は変わらない
"""
import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_data as BD  # noqa: E402
import review_lib as RV  # noqa: E402
import xblocks as XB  # noqa: E402
from content_lib import load_knowledge, load_problems  # noqa: E402
from latex_html import render  # noqa: E402

fail = []
ok = lambda c, m: None if c else fail.append(m)  # noqa: E731


def LEGACY(blocks, ctx):
    """v0.7.1 までの blocks_html（4種）"""
    out = []
    for b in blocks:
        t = b['type']
        if t == 'text':
            out.append(render(b['tex'], ctx))
        elif t == 'figure':
            out.append(f'<figure class="pfig pl-{b.get("placement", "block")}" data-fig="{BD.esc(b["ref"])}"></figure>')
        elif t == 'parts':
            items = []
            for it in b['items']:
                figs = ''.join(f'<figure class="pfig" data-fig="{BD.esc(r)}"></figure>' for r in it.get('figures', []))
                items.append(f'<li value="{BD.esc(re.sub(r"[^0-9]", "", it["id"]) or 1)}"><span class="lb">({BD.esc(it["id"])})</span>'
                             f'{render(it["tex"], ctx)}{figs}</li>')
            out.append('<ol>' + ''.join(items) + '</ol>')
        elif t == 'simulation':
            out.append(f'<div class="psim" data-cap="{BD.esc(b.get("caption", ""))}"></div>')
    return '<br class="p">'.join(x for x in out if x)


K = load_knowledge()
names = {'concept': {c['id']: c['name'] for c in K['concepts']}, 'law': {x['id']: x['name'] for x in K['laws']},
         'misconception': {m['id']: m['wrong'] for m in K['misconceptions']}}
probs = load_problems()

# 1. 後方互換
n = 0
for _, p in probs:
    ctx = {'id': p['id'], 'unknown': set(), 'names': names}
    for blocks in [p['statement']['blocks']] + [s['blocks'] for s in p['solutions']]:
        if any(b['type'] in XB.EXT_TYPES for b in blocks):
            continue
        n += 1
        if BD.blocks_html(blocks, dict(ctx)) != LEGACY(blocks, dict(ctx)):
            fail.append(f'{p["id"]}：拡張ブロックが無いのに HTML が前と違う')
total = sum(1 + len(p['solutions']) for _, p in probs)
with_ext = sum(1 for _, p in probs for bl in [p['statement']['blocks']] + [s['blocks'] for s in p['solutions']] if any(b['type'] in XB.EXT_TYPES for b in bl))
ok(n == total - with_ext and with_ext <= 10, f'後方互換を確かめたブロック列 {n}（全 {total}、拡張ブロックを使う列 {with_ext}）')
# 拡張ブロックを使う解説でも、拡張ブロックより前の既存の部分は前の作り方と同じ HTML（ブロックを足しただけ）
for _, p in probs:
    for sol in p['solutions']:
        bl = sol['blocks']
        if not any(b['type'] in XB.EXT_TYPES for b in bl):
            continue
        k = next(i for i, b in enumerate(bl) if b['type'] in XB.EXT_TYPES)
        ctx = {'id': p['id'], 'unknown': set(), 'names': names}
        ok(BD.blocks_html(bl, dict(ctx)).startswith(LEGACY(bl[:k], dict(ctx))), f'{p["id"]}：拡張ブロックより前の解説が前と同じ HTML')

# 2. 10種の HTML
ctx = {'id': 'TEST', 'unknown': set(), 'names': names}
law0, con0, mc0 = K['laws'][0]['id'], K['concepts'][0]['id'], K['misconceptions'][0]['id']
blocks = [
    {'type': 'text', 'tex': '(1) \\eqref{A}より $v=1$．'},
    {'type': 'concept', 'part': '1', 'law': law0, 'concept': con0, 'tex': '保存則を使う．'},
    {'type': 'equation', 'part': '1', 'label': 'A', 'tex': 'mgh=\\frac12mv^2', 'note': 'エネルギー保存'},
    {'type': 'derivation', 'part': '1', 'steps': [{'tex': 'v^2=2gh', 'why': '式Ａを $m$ で割る'}, {'tex': 'v=\\sqrt{2gh}'}]},
    {'type': 'diagram', 'part': '1', 'ref': 'a-fig', 'highlight': ['force:N'], 'tex': '垂直抗力に注目する．'},
    {'type': 'plot', 'part': '1', 'ref': 'a-plot', 'annotate': [{'kind': 'slope', 'at': [0, 1], 'tex': '傾き $=-g$'}], 'tex': '傾きを読む．'},
    {'type': 'comparison', 'part': '1', 'rows': [{'label': '摩擦なし', 'tex': '$v=\\sqrt{2gh}$'}, {'label': '摩擦あり', 'tex': '小さくなる'}]},
    {'type': 'reasoning', 'part': '1', 'tex': '途中の運動を問わないので，エネルギーで考える．'},
    {'type': 'warning', 'part': '1', 'misconception': mc0, 'tex': '向きは関係しない．'},
    {'type': 'simulation', 'part': '1', 'caption': '確かめる', 'preset': {'h': 2}, 'try': '高さを変える'},
    {'type': 'summary', 'part': '1', 'points': ['保存則', '向きによらない']},
]
h = BD.blocks_html(blocks, dict(ctx))
for t in XB.EXT_TYPES:
    ok(f'class="xb xb-{t}' in h, f'{t} ブロックの HTML が無い')
ok(h.count('data-part="1"') == 10, f'part の印の数 {h.count("data-part=\"1\"")}')
ok('<span class="eqref" data-eq="A">式Ａ</span>' in h, '\\eqref{A} が「式Ａ」の参照になる')
ok(f'href="#law={law0}"' in h, '法則へのリンク')
ok('data-annot=' in h and 'data-hl="force:N"' in h, 'グラフの注記・図の強調の属性')
ok('data-preset=' in h and 'xtry' in h, 'シミュレーションの条件と「試すこと」')
ok('xai' not in h and 'data-origin' not in h, '人が書いたブロックに AI の印は付かない')
ha = BD.blocks_html([{'type': 'reasoning', 'tex': 'x'}], dict(ctx), origin='ai')
ok('xb-ai' in ha and 'AI が補った説明（未確認）' in ha and 'data-origin="ai"' in ha, 'AI の下書きには印が付く')
ok(BD.blocks_html([{'type': 'simulation', 'caption': 'c'}], dict(ctx)) == '<div class="psim" data-cap="c"></div>', '今の形の simulation ブロックは今と同じ HTML')

# 3. 検査
errs = []
E = lambda w, m: errs.append(m)  # noqa: E731


def chk(bl, **kw):
    errs.clear()
    XB.check_blocks(bl, 'T', ['1', '2'], {'a-fig'}, K, E, **kw)
    return list(errs)


ok(not chk(blocks[:5]), f'正しいブロックで検査に落ちる：{chk(blocks[:5])}')
ok(any('proposals' in e for e in chk([{'type': 'reasoning', 'tex': 'x', 'origin': 'ai'}])), 'problem.json の AI の下書きは落ちる')
ok(chk([{'type': 'reasoning', 'tex': 'x', 'origin': 'ai'}], allow_ai=True) == [], '下書き（proposals）では origin: ai を書ける')
ok(any('part 3' in e for e in chk([{'type': 'reasoning', 'part': '3', 'tex': 'x'}])), '無い小問の part は落ちる')
ok(any('図 b-fig' in e for e in chk([{'type': 'diagram', 'ref': 'b-fig'}])), '無い図は落ちる')
ok(any('\\eqref{B}' in e for e in chk([{'type': 'text', 'tex': '式\\eqref{B}より'}])), '無い式の参照は落ちる')
ok(any('重複' in e for e in chk([{'type': 'equation', 'label': 'A', 'tex': 'x'}, {'type': 'equation', 'label': 'A', 'tex': 'y'}])), '式のラベルの重複は落ちる')
ok(any('問題文' in e for e in chk([{'type': 'summary', 'tex': 'x'}], in_statement=True)), '問題文の解説ブロックは落ちる')
ok(any('誤概念' in e for e in chk([{'type': 'warning', 'tex': 'x', 'misconception': 'MC-NONE'}])), '無い誤概念は落ちる')

# 4. 下書きを出すかどうか
_, p0 = probs[0]
hsh = RV.problem_hash(p0)
prop = {'status': 'shown', 'basis': hsh}
ok(XB.proposal_visible(prop, p0, None, hsh)[0], '台帳に無い問題には出す')
ok(XB.proposal_visible(prop, p0, {'state': 'unchecked'}, hsh)[0], '未確認の問題には出す')
ok(not XB.proposal_visible(prop, p0, {'state': 'human_ok'}, hsh)[0], '人間確認済みの問題には出さない')
ok(not XB.proposal_visible(prop, p0, {'state': 'in_review'}, hsh)[0], '確認中の問題には出さない')
ok(not XB.proposal_visible(dict(prop, status='draft'), p0, None, hsh)[0], 'draft は出さない')
ok(not XB.proposal_visible(dict(prop, basis='x'), p0, None, hsh)[0], '問題が変わった後の下書きは出さない')

# 5. 通し（一時的な写しで）
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    shutil.copytree(ROOT / 'content', td / 'content')
    pid = 'MEC-ENE-401'   # 下書きの無い問題で試す
    assert not (ROOT / 'content' / 'proposals' / f'{pid}.json').exists()
    p = next(p for _, p in probs if p['id'] == pid)
    led_before = (td / 'content' / 'reviews.json').read_bytes()
    (td / 'content' / 'proposals').mkdir(exist_ok=True)
    pr = {'format': XB.PROPOSAL_FORMAT, 'id': pid, 'author': 'ai', 'status': 'shown', 'created': '2026-12-19',
          'basis': RV.problem_hash(p), 'blocks': [{'type': 'reasoning', 'part': '1', 'tex': '途中の運動によらないので，エネルギーで考える．'}]}
    (td / 'content' / 'proposals' / f'{pid}.json').write_text(json.dumps(pr, ensure_ascii=False), encoding='utf-8')
    BD.build(td / 'content', td / 'data')
    BD.build(ROOT / 'content', td / 'data0')
    idx = json.loads((td / 'data' / 'index.json').read_text(encoding='utf-8'))
    unit = next(e['f'] for e in idx['problems'] if e['id'] == pid)
    a = json.loads((td / 'data' / f'f-{unit}.json').read_text(encoding='utf-8'))
    b = json.loads((td / 'data0' / f'f-{unit}.json').read_text(encoding='utf-8'))
    ok('AI が補った説明（未確認）' in a[pid].get('sa', '') and a[pid].get('ai') == 1, '下書きが印つきで入る（解説 s とは別の sa に）')
    ok(idx['dataVersion'] != json.loads((td / 'data0' / 'index.json').read_text(encoding='utf-8'))['dataVersion'], '下書きを足すと dataVersion が変わる（端末のキャッシュが入れかわる）')
    ok(a[pid]['s'] == b[pid]['s'], '既存の解説の HTML（s）は1文字も変わらない')
    others = [k for k in a if k not in ('_meta', pid) and a[k] != b.get(k)]
    ok(not others, f'ほかの問題は変わらない（変わった：{others[:3]}）')
    ok((td / 'content' / 'reviews.json').read_bytes() == led_before, '台帳は変わらない')
    p2 = json.loads(next((td / 'content' / 'problems').glob(f'*/{pid}/problem.json')).read_text(encoding='utf-8'))
    ok(RV.problem_hash(p2) == RV.problem_hash(p), 'problem.json と problem_hash は変わらない')
    # 人間確認済みにした台帳では出さない
    led = json.loads(led_before)
    led['items'][pid] = {'state': 'in_review'}
    (td / 'content' / 'reviews.json').write_text(json.dumps(led, ensure_ascii=False), encoding='utf-8')
    BD.build(td / 'content', td / 'data2')
    c = json.loads((td / 'data2' / f'f-{unit}.json').read_text(encoding='utf-8'))
    ok('AI が補った説明' not in c[pid].get('sa', '') and 'sa' not in c[pid], '確認中の問題には下書きを出さない')

if fail:
    print('\n'.join(fail))
    sys.exit(1)
print(f'解説ブロック：後方互換 {n} 列・10種の HTML・検査・下書きの出し方・通しの確認がすべて OK')

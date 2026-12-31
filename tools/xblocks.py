"""解説の拡張ブロック（v0.7.2・Phase 2-1。設計は docs/explanation_schema_design.md）

problem.json の solutions[].blocks に、今の text・figure・parts・simulation に加えて次の10種を任意で書ける：
  concept・equation・derivation・diagram・plot・comparison・reasoning・warning・simulation（拡張）・summary

共通の項目（任意）：
  part    どの小問の解説か（"2"・"main"）。画面では、その小問の枠に入る
  id      ブロックの ID

AI の下書き（人が確かめていない補足）は problem.json に書かない。content/proposals/<問題ID>.json に置く（下の load_proposals）。
  - 人の確認の台帳（content/reviews.json）と problem_hash は problem.json だけから作るので、proposals は確認の状態を変えない
  - 画面には「AI が補った説明（未確認）」の印を付けて出す。ただし人間確認済み・確認中の問題と、問題が変わった後の下書きは出さない
"""
import json
import re

EXT_TYPES = ('concept', 'equation', 'derivation', 'diagram', 'plot', 'comparison', 'reasoning', 'warning', 'summary')
PROPOSAL_FORMAT = 'butsuriba.proposal/1'
FULLWIDTH = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', 'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ０１２３４５６７８９')
TITLE = {'concept': '使うこと', 'reasoning': 'なぜこの方法か', 'warning': '注意', 'summary': 'まとめ',
         'derivation': '式の変形', 'comparison': '比べる', 'diagram': '図で見る', 'plot': 'グラフで見る'}
# 確認中・確認済みの問題には AI の下書きを出さない（確認の途中や確認の後に、確かめていない説明が混ざらないように）
HOLD_STATES = {'in_review', 'human_ok'}


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def eq_label(lab):
    return '式' + str(lab).translate(FULLWIDTH)


def figure_refs_ext(b):
    """拡張ブロックが参照する図 ID"""
    t = b['type']
    if t in ('diagram', 'plot'):
        return [b['ref']]
    if t == 'comparison':
        return list(b.get('plots', []))
    return []


def _attrs(b, origin):
    a = f' class="xb xb-{b["type"]}{" xb-ai" if origin == "ai" else ""}"'
    if b.get('part'):
        a += f' data-part="{esc(b["part"])}"'
    if b.get('id'):
        a += f' data-id="{esc(b["id"])}"'
    if origin == 'ai':
        a += ' data-origin="ai"'
    return a


def ext_html(b, render, ctx, names, origin='human'):
    """拡張ブロック1つを HTML に。render は latex_html.render、names は概念・法則・誤概念の名前"""
    t = b['type']
    head = ''
    badge = '<span class="xai">AI が補った説明（未確認）</span>' if origin == 'ai' else ''

    def box(title, body):
        return f'<div{_attrs(b, origin)}><div class="xh">{esc(title)}{badge}</div><div class="xbody">{body}</div></div>'

    if t == 'concept':
        links = []
        if b.get('law'):
            links.append(f'<a class="chip plain" href="#law={esc(b["law"])}">{esc(names["law"].get(b["law"], b["law"]))}</a>')
        if b.get('concept'):
            links.append(f'<span class="chip plain">{esc(names["concept"].get(b["concept"], b["concept"]))}</span>')
        body = (render(b['tex'], ctx) if b.get('tex') else '') + (f'<div class="xlinks">{"".join(links)}</div>' if links else '')
        return box(TITLE[t], body)
    if t == 'equation':
        note = f'<div class="xnote">{render(b["note"], ctx)}</div>' if b.get('note') else ''
        return (f'<div{_attrs(b, origin)} data-eq="{esc(b["label"])}"><div class="xeq"><span class="xeql">{esc(eq_label(b["label"]))}</span>'
                f'<div class="dm">\\[{b["tex"]}\\]</div></div>{note}{badge}</div>')
    if t == 'derivation':
        steps = ''.join(f'<li><div class="dm">\\[{s["tex"]}\\]</div>'
                        + (f'<div class="xwhy">{render(s["why"], ctx)}</div>' if s.get('why') else '') + '</li>' for s in b['steps'])
        return box(b.get('title') or TITLE[t], f'<ol class="xsteps">{steps}</ol>')
    if t in ('diagram', 'plot'):
        data = ''
        if t == 'diagram' and b.get('highlight'):
            data = f' data-hl="{esc(" ".join(b["highlight"]))}"'
        if t == 'plot' and b.get('annotate'):
            data = f' data-annot="{esc(json.dumps(b["annotate"], ensure_ascii=False, separators=(",", ":")))}"'
        fig = f'<figure class="pfig pl-block" data-fig="{esc(b["ref"])}"{data}></figure>'
        notes = ''
        if t == 'plot' and b.get('annotate'):
            notes = '<ul class="xannot">' + ''.join(f'<li>{render(a["tex"], ctx)}</li>' for a in b['annotate'] if a.get('tex')) + '</ul>'
        cap = render(b['tex'], ctx) if b.get('tex') else ''
        return box(b.get('title') or TITLE[t], fig + notes + cap)
    if t == 'comparison':
        rows = ''.join(f'<tr><th>{render(r["label"], ctx)}</th><td>{render(r["tex"], ctx)}</td></tr>' for r in b.get('rows', []))
        figs = ''.join(f'<figure class="pfig pl-block" data-fig="{esc(r)}"></figure>' for r in b.get('plots', []))
        return box(b.get('title') or TITLE[t], (f'<table class="xcmp">{rows}</table>' if rows else '') + figs)
    if t in ('reasoning', 'warning'):
        link = ''
        if t == 'warning' and b.get('misconception'):
            link = f'<div class="xlinks"><span class="chip plain">よくある誤り：{esc(names["misconception"].get(b["misconception"], b["misconception"]))}</span></div>'
        return box(TITLE[t], render(b['tex'], ctx) + link)
    if t == 'summary':
        pts = ''.join(f'<li>{render(x, ctx)}</li>' for x in b.get('points', []))
        return box(TITLE[t], (render(b['tex'], ctx) if b.get('tex') else '') + (f'<ul>{pts}</ul>' if pts else ''))
    raise ValueError(f'知らないブロック {t}')


def simulation_html(b, origin='human'):
    """simulation ブロック（今の形 {caption} に、preset・try を足せる）。今の形だけなら今と同じ HTML"""
    extra = ''
    if b.get('preset'):
        extra += f' data-preset="{esc(json.dumps(b["preset"], ensure_ascii=False, separators=(",", ":")))}"'
    if b.get('part') and not b.get('try'):
        extra += f' data-part="{esc(b["part"])}"'
    if origin == 'ai':
        extra += ' data-origin="ai"'
    html = f'<div class="psim" data-cap="{esc(b.get("caption", ""))}"{extra}></div>'
    if b.get('try'):
        html = f'<div class="xb xb-simulation{" xb-ai" if origin == "ai" else ""}"' + (f' data-part="{esc(b["part"])}"' if b.get('part') else '') + \
               f'>{html}<div class="xtry">試すこと：{esc(b["try"])}</div></div>'
    return html


EQ_OPEN, EQ_CLOSE = '\ue000', '\ue001'


def protect_eqref(tex):
    """\\eqref{A} を、latex_html.render が消さない印に置き換える（render の後で replace_eqref が「式Ａ」にする）"""
    return re.sub(r'\\eqref\{([A-Za-z0-9]+)\}', lambda m: EQ_OPEN + m.group(1) + EQ_CLOSE, tex)


def replace_eqref(html, labels):
    """印にした \\eqref{A} を「式Ａ」の参照にする（定義のない参照は \\eqref{A} のまま残す。検査で落とす）"""
    return re.sub(EQ_OPEN + r'([A-Za-z0-9]+)' + EQ_CLOSE,
                  lambda m: f'<span class="eqref" data-eq="{esc(m.group(1))}">{esc(eq_label(m.group(1)))}</span>'
                  if m.group(1) in labels else '\\eqref{' + m.group(1) + '}', html)


def check_blocks(blocks, where, part_ids_, fig_ids, K, err, in_statement=False, allow_ai=False, known_labels=()):
    """拡張ブロックの意味の検査（Schema で見られないもの）"""
    concepts = {c['id'] for c in K['concepts']}
    laws = {x['id'] for x in K['laws']}
    mcs = {m['id'] for m in K['misconceptions']}
    labels, ids = set(), set()
    for b in blocks:
        t = b['type']
        if in_statement and (t in EXT_TYPES or (t == 'simulation' and set(b) - {'type', 'caption'})):
            err(where, f'解説用のブロック {t} が問題文にあります')
        if b.get('origin') == 'ai' and not allow_ai:
            err(where, 'AI の下書き（origin: ai）は problem.json に書かず、content/proposals/<問題ID>.json に置いてください')
        if b.get('part') and b['part'] not in part_ids_ and not (b['part'] == 'main' and not part_ids_):
            err(where, f'ブロック {t} の part {b["part"]} が問題の小問にありません')
        if b.get('id'):
            if b['id'] in ids:
                err(where, f'ブロック ID {b["id"]} が重複しています')
            ids.add(b['id'])
        if t in ('diagram', 'plot') and not (b.get('tex') or '').strip():
            err(where, f'{t} ブロック（{b["ref"]}）に、図から何を読み取るかの説明（tex）がありません（図を置くだけにしない）')
        for r in figure_refs_ext(b):
            if r not in fig_ids:
                err(where, f'ブロック {t} が図 {r} を参照していますが、figures にありません')
        if t == 'concept':
            if b.get('concept') and b['concept'] not in concepts:
                err(where, f'概念 {b["concept"]} が concepts.json にありません')
            if b.get('law') and b['law'] not in laws:
                err(where, f'法則 {b["law"]} が laws.json にありません')
            if not (b.get('tex') or b.get('concept') or b.get('law')):
                err(where, 'concept ブロックに tex・concept・law のどれもありません')
        if t == 'warning' and b.get('misconception') and b['misconception'] not in mcs:
            err(where, f'誤概念 {b["misconception"]} が misconceptions.json にありません')
        if t == 'equation':
            if b['label'] in labels:
                err(where, f'式のラベル {b["label"]} が重複しています')
            labels.add(b['label'])
    texts = json.dumps(blocks, ensure_ascii=False)
    for lab in re.findall(r'\\\\eqref\{([A-Za-z0-9]+)\}', texts):
        if lab not in labels and lab not in known_labels:
            err(where, f'\\eqref{{{lab}}} の式 {lab} がありません')
    return labels


def load_proposals(content):
    """content/proposals/<問題ID>.json を読む → {問題ID: 下書き}"""
    d = content / 'proposals'
    out = {}
    if not d.exists():
        return out
    for f in sorted(d.glob('*.json')):
        out[f.stem] = json.loads(f.read_text(encoding='utf-8'))
    return out


def proposal_visible(prop, p, ledger_item, problem_hash):
    """下書きを画面に出すか：(出す, 理由)"""
    if prop.get('status') != 'shown':
        return False, f'status が {prop.get("status")}'
    if ledger_item and ledger_item.get('state') in HOLD_STATES:
        return False, f'人の確認が {ledger_item.get("state")}（確認中・確認済みの問題には出さない）'
    if prop.get('basis') != problem_hash:
        return False, '下書きを作った後に問題が変わった（basis が今の problem_hash と違う）'
    return True, ''

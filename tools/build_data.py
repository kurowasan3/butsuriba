#!/usr/bin/env python3
"""正規データ（content/）→ アプリ用データ（data/）

    python3 tools/build_data.py [content フォルダ] [data フォルダ]

書き出すもの
  data/index.json        一覧（単元・問題の要約）。format = "celestia.data/1"
  data/f-<単元ID>.json    本文（問題文・答え・解説の HTML と、図の情報）
  data/knowledge.json    概念・法則・誤概念・シミュレーション登録簿
  data/search.json       検索用の索引
  data/collections.json  問題セット
  data/cards.json        暗記カード（定義・法則・誤概念から。tools/build_cards.py）
  data/assets/<問題ID>/  図のファイル（名前に中身のハッシュを付ける＝内容が変わればキャッシュも変わる）

Lemma（v0.28）と同じ形で足すもの
  本文の "ch"   選択式の選択肢（content/choices.json から。tools/make_choices.mjs で作る）。入力欄の順の配列で、
                各欄は [正解の TeX, 誤答の TeX, …]（表示のときに混ぜる）か null（その欄は入力式）。
                choices.json の spec が今の入力用の答えと同じときだけ出す（違えば古い選択肢なので出さない）
  一覧の "ch": 1  選択肢がある問題
  一覧の "v"    頻出度 1=低・3=高（2=中は書かない）。problem.json の "value"、なければ content/values.json の判定
                （問題文のハッシュが今の問題文と同じときだけ。tools/values.py で点検・更新）

本文の HTML では、図は <figure class="pfig" data-fig="図ID"></figure> の空の枠として置き、
アプリが表示するときに figs の情報で中身を入れる（解答用の図は答え合わせまで入れない）。
quality.status が "published" 以外の問題は出さない。
"""
import datetime
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_lib import CONTENT, ROOT, load_knowledge, load_problems, read, statement_hash  # noqa: E402
from latex_html import WARN, render  # noqa: E402
import xblocks as XB  # noqa: E402
import answer_core as AC  # noqa: E402
import tags as TG  # noqa: E402
import review_lib as RV  # noqa: E402
from build_cards import build_cards  # noqa: E402

FORMAT = 'celestia.data/1'
LEVELS = {0: '基礎', 1: '標準', 2: '入試基礎', 3: '入試標準', 4: '入試発展', 5: '物理探究'}


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def blocks_html(blocks, ctx, origin='human'):
    out = []
    labels = {b['label'] for b in blocks if b['type'] == 'equation'} | ctx.get('eq_labels', set())
    # 式の参照 \eqref{A}（v0.7.2）：render が消さないように印にしておく。式の無いブロック列では今の render のまま（前と同じ）
    rnd = (lambda tex, c: render(XB.protect_eqref(tex), c)) if labels else render
    for b in blocks:
        t = b['type']
        if t == 'text':
            out.append(rnd(b['tex'], ctx))
        elif t == 'figure':
            pl = b.get('placement', 'block')
            out.append(f'<figure class="pfig pl-{pl}" data-fig="{esc(b["ref"])}"></figure>')
        elif t == 'parts':
            items = []
            for it in b['items']:
                figs = ''.join(f'<figure class="pfig" data-fig="{esc(r)}"></figure>' for r in it.get('figures', []))
                items.append(f'<li value="{esc(re.sub(r"[^0-9]", "", it["id"]) or 1)}"><span class="lb">({esc(it["id"])})</span>'
                             f'{rnd(it["tex"], ctx)}{figs}</li>')
            out.append('<ol>' + ''.join(items) + '</ol>')
        elif t == 'simulation':
            # 今の形（caption だけ）は今と同じ HTML。preset・try・part（v0.7.2）があるときだけ足す
            out.append(XB.simulation_html(b, origin))
        elif t in XB.EXT_TYPES:
            out.append(XB.ext_html(b, rnd, ctx, ctx['names'], origin))
    html = '<br class="p">'.join(x for x in out if x)
    return XB.replace_eqref(html, labels) if labels else html


def answer_html(parts, ctx, questions=None):
    """答え欄の HTML。questions（小問の問い）を渡すと、答えだけに縮めたもの（tools/answer_core.py。v0.7.4）"""
    tex = (lambda p: AC.answer_core(p['tex'], (questions or {}).get(p['id']))) if questions is not None else (lambda p: p['tex'])
    if len(parts) == 1 and parts[0]['id'] == 'main':
        return render(tex(parts[0]), ctx)
    return '　'.join(f'({p["id"]}) {render(tex(p), ctx)}' for p in parts)


def part_questions(blocks):
    """小問の問い { 小問ID: tex }（問題文の parts ブロックから）"""
    return {it['id']: it.get('tex', '') for b in blocks if b.get('type') == 'parts' for it in b.get('items', [])}


def grading_spec(parts):
    """小問ごとの入力用の答えを、js/answer.js の書式（1行1小問）にまとめる"""
    lines = []
    for p in parts:
        if 'grading' not in p:
            continue
        lines.append(p['grading'] if p['id'] == 'main' else f'({p["id"]}) {p["grading"]}')
    return '\n'.join(lines) if lines else None


def asset_name(path):
    h = hashlib.sha256(path.read_bytes()).hexdigest()[:8]
    return f'{path.stem}-{h}{path.suffix}'


def plain(tex):
    """検索用の平文：数式と命令を除く"""
    t = re.sub(r'\$[^$]*\$|\\\[.*?\\\]', ' ', str(tex or ''), flags=re.S)
    t = re.sub(r'\\[a-zA-Z]+', ' ', t)
    return re.sub(r'[{}\\&]', ' ', t)


def data_version(content, problem_dirs):
    h = hashlib.sha256()
    files = [content / n for n in ('taxonomy.json', 'concepts.json', 'laws.json', 'misconceptions.json',
                                   'simulations.json', 'tags.json', 'choices.json', 'values.json', 'experiments.json', 'revisions.json')]
    files += sorted((content / 'collections').glob('*.json')) if (content / 'collections').exists() else []
    # v0.7.2：AI の下書きと、それを出すかを決める人の確認の台帳も、画面に出る data を変えるので版に入れる
    if (content / 'proposals').exists() and any((content / 'proposals').glob('*.json')):
        files += sorted((content / 'proposals').glob('*.json')) + [content / 'reviews.json']
    for d in problem_dirs:
        files += sorted(p for p in d.iterdir() if p.is_file() and not p.name.endswith('.fig.json'))
    for p in files:
        if p.exists():
            h.update(str(p.relative_to(content)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()[:12]


def experiment_html(x, ctx):
    """予測 → 実験の登録（content/experiments.json）を、問題の predict と同じ形の HTML 付きにする"""
    return {**x, 'html': render(x['prompt'], ctx),
            'choices': [{**c, 'html': render(c['tex'], ctx)} for c in x['choices']],
            'explain': {**x['explain'], 'html': render(x['explain']['tex'], ctx)}}


def build(content=CONTENT, out=ROOT / 'data'):
    content, out = Path(content), Path(out)
    K = load_knowledge(content)
    tax = K['taxonomy']
    probs = load_problems(content)
    version = data_version(content, [d for d, _ in probs])
    field_name = {f['key']: f.get('subject', f['name']) for f in tax['fields']}   # 科目区分（理系物理の5分野。MSY・ESY は力学・電磁気の中）
    field_order = {f['key']: f['order'] for f in tax['fields']}
    units = sorted(tax['units'], key=lambda u: (field_order[u['field']], u['order']))
    tagdict = TG.load(content)
    cmap = TG.canonical_map(tagdict) if tagdict else {}
    concept_name = {c['id']: c['name'] for c in K['concepts']}
    law_name = {x['id']: x['name'] for x in K['laws']}
    unknown = set()
    choices = read(content / 'choices.json') if (content / 'choices.json').exists() else {}
    values = read(content / 'values.json') if (content / 'values.json').exists() else {}
    reviews = RV.load(content / 'reviews.json')
    names = {'concept': concept_name, 'law': law_name, 'misconception': {m['id']: m['wrong'] for m in K['misconceptions']}}
    proposals = XB.load_proposals(content)   # v0.7.2：AI の下書き（未確認の補足）

    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('f-*.json'):
        old.unlink()
    if (out / 'assets').exists():
        shutil.rmtree(out / 'assets')

    # 内容の版の台帳（v0.9.1。tools/check_revisions.py・Lemma v0.70.14 と同じ）：本質的に改題した問題に版 ep と時刻 rs（ミリ秒）を付ける。
    #   アプリは ep の版より前の学習記録を「旧版の記録」として残し、復習・定着度・統計には使わない（js/revisions.js）
    rpath = content / 'revisions.json'
    revs = json.loads(rpath.read_text(encoding='utf-8')).get('problems', {}) if rpath.exists() else {}
    index, bodies, search, hidden = [], {}, [], 0
    for d, p in probs:
        if p['quality']['status'] != 'published':
            hidden += 1
            continue
        ctx = {'id': p['id'], 'unknown': unknown, 'names': names}
        e = {'id': p['id'], 'f': p['unit'], 'lv': p['level'], 'fm': p['format']}
        rv = revs.get(p['id'])
        if rv and rv.get('epoch', 1) > 1:
            e['ep'] = rv['epoch']
            e['rs'] = int(datetime.datetime.fromisoformat(rv['since'].replace('Z', '+00:00')).timestamp() * 1000)
        if p.get('minutes'):
            e['t'] = p['minutes']
        if p.get('topic'):
            e['th'] = p['topic']
        if p.get('course'):
            e['co'] = p['course']
        tg = list(dict.fromkeys(TG.to_canonical(t, cmap) for t in p.get('tags', [])))
        if tg:
            e['tg'] = tg
        if p['concepts']:
            e['c'] = p['concepts']
        if p['misconceptions']:
            e['m'] = p['misconceptions']
        if p['laws']:
            e['l'] = p['laws']
        if p.get('simulation'):
            e['sim'] = p['simulation']['id']
        if p.get('predict'):
            e['pr'] = 1
        if p['quality'].get('verified'):
            e['ok'] = 1
        # 人間確認済み（v0.7.1）：content/reviews.json で12項目を確認し、確認後に問題が変わっていないものだけ。
        # 自動テストに通ったこと（採点できる）とは別に数える
        if RV.is_human_ok(reviews['items'].get(p['id']), p):
            e['hv'] = 1
        # 頻出度：problem.json の value、なければ判定済みのもの（問題文が同じときだけ）。2（中）は書かない
        v = p.get('value')
        if not v:
            jv = values.get(p['id'])
            if jv and jv.get('h') == statement_hash(p):
                v = jv['v']
        if v and v != 2:
            e['v'] = v
        # 図：ファイルを data/assets/<ID>/ に写し、本文からは ID で引く
        figs = {}
        for fg in p['figures']:
            info = {k: fg[k] for k in ('role', 'kind', 'format', 'alt') if k in fg}
            if fg.get('caption'):
                info['cap'] = render(fg['caption'], ctx)
            if fg.get('width'):
                info['w'] = fg['width']
            if fg.get('src'):
                src = d / fg['src']
                name = asset_name(src)
                dst = out / 'assets' / p['id'] / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
                info['src'] = f'data/assets/{p["id"]}/{name}'
            if fg.get('sim'):
                info['sim'] = fg['sim']
            if fg.get('plot'):
                info['plot'] = fg['plot']
            if fg.get('figure'):   # v0.7.2：場面から描く物理図の型
                info['figure'] = fg['figure']
            figs[fg['id']] = info
        sol = p['solutions'][0]
        full = answer_html(p['answer']['parts'], ctx)   # 問題データのとおりの答え（補足つき）
        b = {'q': blocks_html(p['statement']['blocks'], ctx),
             'a': answer_html(p['answer']['parts'], ctx, part_questions(p['statement']['blocks'])),
             's': blocks_html(sol['blocks'], ctx),
             'k': render(p['idea']['tex'], ctx) if p.get('idea') else ''}
        # 小問ごとの答え（答えだけに縮めたもの）：解説の小問の枠に答の枠が無いとき、終わりに答の枠として出す（v0.7.4。見本の縦書き式）
        qs = part_questions(p['statement']['blocks'])
        ap = {pt['id']: render(AC.answer_core(pt['tex'], qs.get(pt['id'])), ctx) for pt in p['answer']['parts'] if pt['id'] != 'main'}
        if ap:
            b['ap'] = ap
        if full != b['a']:
            b['af'] = full   # 答え欄では補足を外したので、もとの表記も持つ（「答えの表記（問題データ）」に出す）
        # AI の下書き（content/proposals/）：出してよいものだけ、解説の後ろに「AI が補った説明（未確認）」として足す。
        # problem.json は変えないので、人の確認の台帳（problem_hash）にも影響しない
        prop = proposals.get(p['id'])
        if prop:
            ok_, _ = XB.proposal_visible(prop, p, reviews['items'].get(p['id']), RV.problem_hash(p))
            if ok_:
                for fg in prop.get('figures', []):   # 下書きの図（場面から描くものだけ）：答え合わせの後に、AI の補足として出す
                    info = {'role': 'answer', 'kind': fg['kind'], 'format': fg['format'], 'alt': fg['alt'], 'sim': fg['sim'], 'ai': 1}
                    for k in ('plot', 'figure'):
                        if fg.get(k):
                            info[k] = fg[k]
                    cap = (fg.get('caption') or '') + (('（数値は例：' + fg['example'] + '）') if fg.get('example') else '')
                    if cap:
                        info['cap'] = render(cap, ctx)
                    figs[fg['id']] = info
                pctx = dict(ctx, eq_labels={x['label'] for x in sol['blocks'] if x['type'] == 'equation'})
                extra = blocks_html(prop['blocks'], pctx, origin='ai')
                b['sa'] = extra   # 解説（s）とは分けて持つ：既存の解説の HTML は1文字も変えない。画面で s の後ろにつなげて描く
                b['ai'] = 1
        alts = [s for s in p['solutions'][1:]]
        if alts:
            b['alt'] = [{'id': s['id'], 'kind': s['kind'], 'html': blocks_html(s['blocks'], ctx)} for s in alts]
        if figs:
            b['figs'] = figs
        spec = grading_spec(p['answer']['parts'])
        if spec:
            b['in'] = spec
            e['in'] = 1
            ch = choices.get(p['id'])
            if ch and ch['spec'] == spec and any(ch['f']):
                b['ch'] = ch['f']      # 選択式の選択肢（欄の順。先頭が正解、表示のときに混ぜる。null の欄は入力式）
                e['ch'] = 1
        wrong = {pt['id']: pt['wrong'] for pt in p['answer']['parts'] if pt.get('wrong')}
        if wrong:
            b['wrong'] = wrong
        if p.get('simulation'):
            b['sim'] = p['simulation']
        if p.get('predict'):
            pr = dict(p['predict'])
            pr['choices'] = [{**c, 'html': render(c['tex'], ctx)} for c in pr['choices']]
            if pr.get('explain', {}).get('tex'):
                pr['explain'] = {**pr['explain'], 'html': render(pr['explain']['tex'], ctx)}
            b['predict'] = pr
        if p.get('choices'):
            b['choices'] = [{**c, 'html': render(c['tex'], ctx)} for c in p['choices']]
        if p['laws']:
            b['laws'] = p['laws']
        index.append(e)
        bodies.setdefault(p['unit'], {'_meta': {'dataVersion': version}})[p['id']] = b
        words = [p.get('topic', ''), field_name[p['field']]] + tg + [concept_name.get(c, '') for c in p['concepts']] \
            + [law_name.get(x, '') for x in p['laws']]
        text = ' '.join(blocks_html_text(p['statement']['blocks']))
        search.append([p['id'], TG.norm(plain(' '.join(words)) + ' ' + plain(text))])

    fields = [{'key': u['key'], 'subject': field_name[u['field']], 'fieldKey': u['field'], 'name': u['name']}
              for u in units if u['key'] in bodies]
    idx = {'format': FORMAT, 'dataVersion': version, 'generated': read(content / 'meta.json')['generated'],
           'source': 'content/', 'count': len(index), 'levels': LEVELS,
           'subjects': list(dict.fromkeys(f.get('subject', f['name']) for f in sorted(tax['fields'], key=lambda f: f['order']))),
           'fields': fields, 'problems': index}
    dump(out / 'index.json', idx)
    for key, b in bodies.items():
        dump(out / f'f-{key}.json', b)
    knowledge = {'dataVersion': version,
                 'concepts': K['concepts'],
                 'laws': [law_html(x, unknown) for x in K['laws']],
                 'misconceptions': K['misconceptions'],
                 'simulations': K['simulations'],
                 'experiments': [experiment_html(x, {'id': x['id'], 'unknown': unknown}) for x in K['experiments']]}
    dump(out / 'knowledge.json', knowledge)
    dump(out / 'search.json', {'dataVersion': version, 'items': search})
    ids = {e['id'] for e in index}
    cols = []
    for f in sorted((content / 'collections').glob('*.json')) if (content / 'collections').exists() else []:
        c = read(f)
        if c.get('visibility', 'public') == 'private':
            continue
        items = [it for it in c['items'] if it['id'] in ids]
        if items:
            cols.append({k: v for k, v in {**c, 'items': items}.items() if k != 'schema'})
    cols.sort(key=lambda c: (c.get('order', 10 ** 6), c['id']))
    dump(out / 'collections.json', {'dataVersion': version, 'collections': cols})
    dump(out / 'cards.json', {'dataVersion': version, 'decks': build_cards(content)})
    return {'count': len(index), 'fields': len(fields), 'choice': sum(1 for e in index if e.get('ch')),
            'value': {k: sum(1 for e in index if e.get('v', 2) == k) for k in (1, 2, 3)}, 'hidden': hidden, 'auto': sum(1 for e in index if e.get('in')),
            'figures': sum(len(b.get('figs', {})) for v in bodies.values() for k, b in v.items() if k != '_meta'),
            'dataVersion': version, 'unknown': sorted(unknown), 'warn': list(WARN)}


def law_html(x, unknown):
    """法則：式・条件・根拠・導出の手順を HTML に（数式はアプリの KaTeX が描く）"""
    ctx = {'id': x['id'], 'unknown': unknown}
    out = {**x, 'html': f'${x["tex"]}$', 'condHtml': render(x['conditions'], ctx)}
    if x.get('basis'):
        out['basisHtml'] = render(x['basis'], ctx)
    if x.get('derivation'):
        out['steps'] = [render(st['tex'], ctx) for st in x['derivation']]
    return out


def blocks_html_text(blocks):
    for b in blocks:
        if b['type'] == 'text':
            yield b['tex']
        elif b['type'] == 'parts':
            for it in b['items']:
                yield it['tex']


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def main():
    args = sys.argv[1:]
    r = build(args[0] if args else CONTENT, args[1] if len(args) > 1 else ROOT / 'data')
    print(f"{r['count']}問を書き出しました（{r['fields']}単元、図 {r['figures']}枚、入力して採点できる問題 {r['auto']}問・"
          f"うち選択式の選択肢あり {r['choice']}問、非公開 {r['hidden']}問、dataVersion {r['dataVersion']}）")
    vv = r['value']
    print(f"頻出度：高 {vv[3]}問・中 {vv[2]}問・低 {vv[1]}問")
    if r['unknown']:
        print('文章中の未対応命令（名前だけ表示）:', ', '.join(r['unknown']))
    for w in r['warn'][:50]:
        print('  注意', w)


if __name__ == '__main__':
    main()

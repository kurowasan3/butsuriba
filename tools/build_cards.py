"""暗記カード（data/cards.json）を作る（ALCHEMIA の tools/build_cards.py にならう。v0.9.0）

定義・法則（content/laws.json）と誤概念（content/misconceptions.json）から、分野ごとのデッキを自動で作る。
  → 定義・法則の本文を直すと、カードも同じ内容に直る（食い違わない）

カードの ID は「デッキID/元のID」（例：laws-mec/velocity-def）。覚えた記録がカード ID に結びつくので、
一度使ったデッキID・定義や法則の ID は変えない。
"""
import html

from content_lib import load_knowledge

# 概念の分野 → デッキの分野（力学総合は力学、電磁気学総合は電磁気に入れる）
FIELD_OF = {'MEC': 'MEC', 'MSY': 'MEC', 'THM': 'THM', 'WAV': 'WAV', 'ELM': 'ELM', 'ESY': 'ELM', 'ATM': 'ATM'}
FIELDS = ['MEC', 'THM', 'WAV', 'ELM', 'ATM']
ORIGIN = {'fundamental': '出発点となる法則', 'empirical': '実験から得た法則', 'derived': '導出できる法則', 'definition': '定義'}


def esc(s):
    return html.escape(s, quote=False)


def build_cards(content):
    K = load_knowledge(content)
    concept = {c['id']: c for c in K['concepts']}

    def field_of(x):
        for cid in x.get('concepts', []):
            if cid in concept:
                return FIELD_OF.get(concept[cid]['field'])
        return None

    decks = []

    def deck(did, name, field, desc, cards):
        if cards:
            decks.append({'id': did, 'name': name, 'field': field, 'desc': desc,
                          'cards': [{**c, 'id': f'{did}/{c["id"]}'} for c in cards]})

    for f in FIELDS:
        low = f.lower()
        deck(f'laws-{low}', '定義・法則', f, '名前から式と成り立つ条件を思い出す（タップで導出・根拠へ）', [
            {'id': l['id'], 'f': f'{esc(l["name"])}<br><small>{ORIGIN.get(l["origin"], "")}</small>',
             'b': f'${esc(l["tex"])}$<br><small>{esc(l["conditions"])}</small>', 'link': f'#law={l["id"]}'}
            for l in K['laws'] if field_of(l) == f])
        deck(f'misc-{low}', 'よくある誤解（○×）', f, '正しいか、まちがいか', [
            {'id': m['id'], 'f': f'○か×か<br>{esc(m["wrong"])}', 'b': f'<b>×</b>　{esc(m["right"])}'}
            for m in K['misconceptions'] if field_of(m) == f])

    lost = [l['id'] for l in K['laws'] if not field_of(l)] + [m['id'] for m in K['misconceptions'] if not field_of(m)]
    if lost:
        raise SystemExit(f'分野の決まらない定義・法則・誤概念があります（concepts を確かめる）：{lost[:10]}')
    ids = [c['id'] for dk in decks for c in dk['cards']]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f'カードの ID が重複しています：{sorted(dup)[:10]}')
    return decks

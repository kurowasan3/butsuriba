"""問題の品質確認（人の確認）の台帳 content/reviews.json を読み書きする（v0.7.1）

台帳は problem.json と分けて持つ（問題文・答え・解説を確認のたびに書き換えない）。
  {
    "format": "butsuriba.reviews/1",
    "checks": [ {"id": "...", "label": "..."} ×12 ],      確認項目の定義（下の CHECKS と同じ）
    "items": {
      "<問題ID>": {
        "state": "unchecked|in_review|needs_fix|fixed|recheck|human_ok",
        "checks": { "<項目ID>": true|false|null },          true 確認した・false 問題あり・null 未確認／該当なし
        "reviewer": "名前", "date": "YYYY-MM-DD", "notes": "…",
        "hash": "問題文・答えのハッシュ（確認したときの版）",
        "history": [ {"state", "reviewer", "date", "note"} ]
      }
    },
    "queue": [ {"id", "tier", "reasons": [...]} ]          最初に確認する問題（tools/review_queue.py が作る）
  }

「人間確認済み（human_ok）」は、12項目すべてが true（該当しない項目は na に入れる）で、確認者と日付があり、
確認したときのハッシュが今の問題と同じときだけ有効。自動テストに通ったことは、ここには書かない。
"""
import hashlib
import json
import os
from pathlib import Path

from content_lib import CONTENT

FORMAT = 'butsuriba.reviews/1'
PATH = Path(os.environ['BUTSURIBA_REVIEWS']) if os.environ.get('BUTSURIBA_REVIEWS') else CONTENT / 'reviews.json'   # テストでは別のファイルに

STATES = {
    'unchecked': '未確認', 'in_review': '確認中', 'needs_fix': '要修正',
    'fixed': '修正済み', 'recheck': '再確認待ち', 'human_ok': '人間確認済み',
}
# 確認項目（12）。物理の正しさ・データの正しさ・採点・学習の流れを分けて見る
CHECKS = [
    ('statement', '問題文：物理的に成り立つ設定で、条件に過不足・矛盾がない'),
    ('figure', '図：問題文と図の記号・向き・値が一致している（図がなければ該当なし）'),
    ('answer', '答え：値・式が正しい（自分で解き直して一致）'),
    ('units', '単位：答え・問題文・解説の単位と次元が正しい'),
    ('sigfig', '有効数字・近似：問題文の指定と答えの桁がそろっている'),
    ('grading', '採点の指定：入力用の答え（grading）が答えと同じ値・式で、欄の分け方が妥当'),
    ('equivalent', '同値な答え：別の正しい書き方・単位・有効数字が正解になる（アプリで入力して確かめた）'),
    ('wrong', '典型的な誤答：誤答が正解にならず、誤答と誤概念の対応（wrong）が妥当'),
    ('solution', '解説：論理に飛躍・誤りがなく、答えと一致している'),
    ('level', 'レベル・時間：難易度（0〜5）と目安時間が内容に合っている'),
    ('links', '概念・法則・誤概念・タグの付け方が内容に合っている'),
    ('sim', 'シミュレーション・予測：条件と結果が問題と一致している（連携がなければ該当なし）'),
]
CHECK_IDS = [c[0] for c in CHECKS]


def problem_hash(p):
    """確認したときの版：問題文・答え・解説・図の指定が変われば変わる（変わったら再確認が要る）"""
    keep = {k: p.get(k) for k in ('statement', 'figures', 'answer', 'solutions', 'level', 'minutes', 'idea', 'concepts', 'laws',
                                  'misconceptions', 'tags', 'predict', 'simulation')}
    return hashlib.sha256(json.dumps(keep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def empty():
    return {'format': FORMAT, 'checks': [{'id': i, 'label': l} for i, l in CHECKS], 'items': {}, 'queue': []}


def load(path=None):
    path = path or PATH
    if not Path(path).exists():
        return empty()
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    d.setdefault('items', {}); d.setdefault('queue', [])
    d['checks'] = [{'id': i, 'label': l} for i, l in CHECKS]
    return d


def save(d, path=None):
    path = Path(path or PATH)
    tmp = path.with_name(path.name + '.tmp')                  # 書きかけで壊さない（書いてから入れ替える）
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    os.replace(tmp, path)


def problems_of(ledger_item, p):
    """台帳の1件を検査して、問題点の一覧を返す（validate_content.py・review_server.py が使う）"""
    errs = []
    st = ledger_item.get('state', 'unchecked')
    if st not in STATES:
        errs.append(f'状態 {st} が不正（{"・".join(STATES)}）')
    chk = ledger_item.get('checks', {})
    for k in chk:
        if k not in CHECK_IDS and k != 'na':
            errs.append(f'確認項目 {k} がない')
    if st == 'human_ok':
        na = set(chk.get('na') or [])
        # 「該当なし」にできない項目：問題文・答え・解説は必ず人が確かめる。採点の指定がある問題は単位・採点の指定も
        must = ['statement', 'answer', 'solution'] + (['grading', 'units'] if p and any('grading' in x for x in p.get('answer', {}).get('parts', [])) else [])
        bad_na = [k for k in must if k in na or chk.get(k) is not True]
        if bad_na:
            errs.append(f'人間確認済みには、次の項目を「確認した」にする必要があります（該当なしにできない）：{", ".join(bad_na)}')
        miss = [k for k in CHECK_IDS if chk.get(k) is not True and k not in na]
        if miss:
            errs.append(f'人間確認済みなのに、確認していない・問題ありの項目がある：{", ".join(miss)}')
        if not ledger_item.get('reviewer') or not ledger_item.get('date'):
            errs.append('人間確認済みには確認者と日付が要る')
    return errs


def is_human_ok(ledger_item, p):
    """人間確認済みとして数えてよいか：状態・12項目・確認者・日付がそろい、確認したあと問題が変わっていない"""
    return (bool(ledger_item) and ledger_item.get('state') == 'human_ok' and not problems_of(ledger_item, p)
            and ledger_item.get('hash') == problem_hash(p))

"""問題の品質確認（人の確認）の台帳 content/reviews.json を読み書きする（v0.7.1）

台帳は problem.json と分けて持つ（問題文・答え・解説を確認のたびに書き換えない）。
  {
    "format": "butsuriba.reviews/1",
    "checks": [ {"id", "group", "groupLabel", "label"} ×12 ], 確認項目の定義（下の CHECKS と同じ。8分類）
    "items": {
      "<問題ID>": {
        "state": "unchecked|in_review|needs_fix|fixed|recheck|human_ok",
        "checks": { "<項目ID>": true|false|null },          true 確認した・false 問題あり・null 未確認／該当なし
        "reviewer": "名前", "date": "YYYY-MM-DD", "notes": "…",
        "hash": "問題文・答えのハッシュ（確認したときの版）",
        "history": [ {"state", "reviewer", "date", "note", "minutes", "checks", "criteria", "criteriaNote"} ]
                                                         確認1回ごと。minutes 確認にかかった分・checks その時点の項目・
                                                         criteria 判断に迷い確認基準の変更が要ると思った（と、その理由）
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
# 確認項目（12・8分類。2026-12-12 に見直した）
# 物理的妥当性（モデル・仮定の選び方）と、計算の正しさ（解答）は分ける：計算が合っていても、モデルが状況に合わないことがある
GROUPS = [
    ('problem', '問題文'), ('physics', '物理的妥当性'), ('answer', '解答'), ('solution', '解説'),
    ('level', '難易度'), ('class', '分類'), ('grading', '採点'), ('rights', '権利'),
]
CHECKS = [
    ('statement', 'problem', '条件・数値・単位に過不足・矛盾がない'),
    ('figure', 'problem', '図表が問題文と一致している（記号・向き・値）'),
    ('physics', 'physics', '現象の説明・使う法則・仮定や近似が、この状況に合っている（計算の正しさとは別に見る）'),
    ('answer', 'answer', '最終結果の値・式が正しい（自分で解き直して一致）'),
    ('units', 'answer', '符号・単位・次元・有効数字が正しい'),
    ('solution', 'solution', '導出過程・論理に飛躍や誤りがない'),
    ('clarity', 'solution', '説明が明瞭で、想定する学習者が追える'),
    ('level', 'level', '学年・難易度（0〜5）・目安時間・必要な前提知識が合っている'),
    ('links', 'class', '単元・概念・能力・誤概念・タグ・シミュレーション／予測との対応が合っている'),
    ('grading', 'grading', '入力用の答えが正しく、欄の分け方が妥当（自動採点の正誤）'),
    ('tolerance', 'grading', '許容範囲が妥当：別の正しい書き方・単位・有効数字が正解に、典型的な誤答が不正解になる（アプリで入れて確かめた）'),
    ('rights', 'rights', '出典・独自性・利用許諾を確かめ、公開してよい'),
]
CHECK_IDS = [c[0] for c in CHECKS]
GROUP_OF = {c[0]: c[1] for c in CHECKS}
# 「該当なし」にできない項目（採点の指定がある問題は grading・tolerance・units も）
MUST = ['statement', 'physics', 'answer', 'solution', 'rights']
MUST_GRADED = ['grading', 'tolerance', 'units']


def problem_hash(p):
    """確認したときの版：問題文・答え・解説・図の指定が変われば変わる（変わったら再確認が要る）"""
    keep = {k: p.get(k) for k in ('statement', 'figures', 'answer', 'solutions', 'level', 'minutes', 'idea', 'concepts', 'laws',
                                  'misconceptions', 'tags', 'predict', 'simulation')}
    return hashlib.sha256(json.dumps(keep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def empty():
    return {'format': FORMAT, 'checks': checks_def(), 'items': {}, 'queue': []}


def checks_def():
    gl = dict(GROUPS)
    return [{'id': i, 'group': g, 'groupLabel': gl[g], 'label': l} for i, g, l in CHECKS]


def load(path=None):
    path = path or PATH
    if not Path(path).exists():
        return empty()
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    d.setdefault('items', {}); d.setdefault('queue', [])
    d['checks'] = checks_def()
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
        must = MUST + (MUST_GRADED if p and any('grading' in x for x in p.get('answer', {}).get('parts', [])) else [])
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

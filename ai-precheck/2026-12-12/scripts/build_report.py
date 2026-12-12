import json, glob, hashlib, datetime
order = open('order.txt').read().split()
mine = {}; find = {}
for f in sorted(glob.glob('mine/*.json')): mine.update(json.load(open(f)))
for f in sorted(glob.glob('findings/*.json')): find.update(json.load(open(f)))
probe = json.load(open('grading_probe.json'))
dups = json.load(open('dups.json'))
queue = {q['id']: q for q in json.load(open('/home/claude/butsuriba/content/reviews.json'))['queue']}
nparts = sum(len(json.load(open(f'keys/{i}.json'))['answer']['parts']) for i in order)

# 採点の所見（機械的な試験の結果を、問題データの指定の問題とエンジンの問題に分けたもの）
DATA = {
 'ATM-RCT-101': ['(2) 単位 MeV がラベル「Q（MeV）」に入っていて入力用の答えに単位がない。「4.87 MeV」と単位を付けると「単位の誤り」になる', '(4) 答えは 1秒あたりの数だが、入力用の答えに /s がない（答えの表記は「個」）'],
 'ELM-CAP-301': ['(3)(5) E の入力用の答えに単位 V/m がない。「3.0×10^4 V/m」と書くと「単位の誤り」になる'],
 'WAV-STS-204': ['(3) 入力用の答えに単位 kg/m がない。単位を付けると「単位の誤り」になる'],
 'ATM-SAI-207': ['(5) σc の入力用の答えに単位 kg/m² がない。単位を付けると「単位の誤り」になる'],
 'ATM-THM-208': ['(6) e/m の入力用の答えに単位 C/kg がない。単位を付けると「単位の誤り」になる'],
 'ELM-DCC-308': ['(3) k・(4) の入力用の答えに単位 W/K・K/s がない。単位を付けると「単位の誤り」になる。k=0.80 が 0.8 と書かれ、2桁の意図が採点に伝わらない'],
 'WAV-STR-101': ['(4) 答えが整数 125 Hz。データは2桁なので 1.3×10^2 Hz と答えると不正解になる'],
 'MEC-ENE-401': ['(3) 196 W・(4) 245 W が整数の答え。2.0×10^2 W・2.5×10^2 W（答えの表記にも「約 2.0×10^2 W」）と答えると不正解になる'],
}
ENGINE = [
 {'id': 'E1', 'what': '単位を換算した入力の「書いた桁の範囲で一致 → 判定不能」の判定が、有効数字の丸めの判定より先に行われる。正しく換算した値（例：4.0×10^-19 J の答えに 2.50 eV）が「正解」でなく「判定不能」になる', 'where': 'js/grading.js gradeExpr', 'examples': 'ATM-PHT-201 (2)(3)、ATM-RYD-202 (5)、ATM-CMP-101 (4)、ELM-CAP-301 (4)(6)、ELM-ACC-405 (2)(6)、ELM-ACC-402 (1)(2)、MEC-ENE-401 (2)'},
 {'id': 'E2', 'what': '答えが無理数・分数のちょうどの値（√5、100√10、500√2、1000/π、π/10、1/√3、2/3）のとき、小数の近似値が正解にならない。答えの表記自体が「≈2.2 A」「≈3.2×10^2 Ω」などの近似値を示している問題でも不正解（1/√3 は「判定不能」）', 'where': 'js/grading.js（有効数字の比較は答えの書き方の桁数だけを使う）', 'examples': 'ELM-ACC-203 (7)、ELM-ACC-405 (2)(5)、ELM-ACC-402 (1)(2)、ATM-SAI-207 (6)、ELM-CAP-104 (5)'},
 {'id': 'E3', 'what': 'LaTeX でギリシャ文字の命令の直後に別の命令が続く（\\omega\\sin）と「読めない命令 \\omegasin」で書き方の誤りになる', 'where': 'js/parser.js latexToPlain', 'examples': 'ELM-ACC-205 (2)(4)'},
 {'id': 'E4', 'what': '単位「/s」（1/s の省略）を単位として読めず、判定不能になる', 'where': 'js/units.js parseUnit / js/grading.js splitUserUnit', 'examples': 'ATM-RCT-101 (4)'},
 {'id': 'E5', 'what': '反発係数・熱効率の文字 e は採点ではネイピア数（2.718…）として扱われ、同値性は e=2.718 の1点だけで確かめられる。今回の誤答はすべて区別できたが、e の値によってだけ違う式は見分けられない（危険は小さい）', 'where': 'js/parser.js CONST_NAMES', 'examples': 'MEC-MOM-408、THM-FST-207 (4)'},
]
UNSURE_GRADING = {'MEC-FRC-306': '(1)(2) 答えが 19.6 N（3桁）、データは2桁。20 N と答えると「有効数字の誤り」になる。どちらを正とするかは人の判断'}

CHECKS = ['statement', 'figure', 'physics', 'answer', 'units', 'solution', 'clarity', 'level', 'links', 'grading', 'tolerance', 'rights']
items = {}
for i in order:
    f = find.get(i, {})
    c = {k: 'ok' for k in CHECKS}
    c['rights'] = 'not_judged'
    c['figure'] = 'partial'      # 図の説明文と図中の文字だけを見た（描画は見ていない）
    c['clarity'] = 'ok_low_confidence'; c['level'] = 'ok_low_confidence'; c['links'] = 'ok_low_confidence'
    issues, unsure = [], []
    for x in f.get('issues', []):
        if x['check'] != 'tolerance': c[x['check']] = 'issue'; issues.append(x)
    for x in f.get('unsure', []): c[x['check']] = 'unsure'; unsure.append(x)
    if i == 'ATM-RCT-101': c['units'] = 'issue'
    if i in DATA:
        c['grading' if i == 'ATM-RCT-101' else 'tolerance'] = 'issue'
        c['tolerance'] = 'issue'
        issues += [{'check': 'tolerance', 'what': w} for w in DATA[i]]
    if i in UNSURE_GRADING: c['tolerance'] = 'unsure'
    eng = [e['id'] for e in ENGINE if i in e['examples']]
    pr = probe.get(i, {})
    items[i] = {
        'tier': queue[i]['tier'], 'reasons': queue[i].get('reasons', []),
        'solve': f.get('solve', '一致'), 'ai_answers': mine.get(i, {}),
        'checks': c, 'issues': issues, 'unsure': unsure,
        'notes': [n for n in f.get('notes', []) if 'notes' in f] + [w['what'] for w in f.get('issues', []) if w['check'] == 'tolerance' and i not in DATA],
        'grading_probe': {'tried': pr.get('tried', 0), 'mismatch': len(pr.get('bad', [])), 'engine_findings': eng},
        'similar': dups[i][:2],
    }
rep = {
  'format': 'butsuriba.ai-precheck/1',
  'date': '2026-12-12',
  'base_commit': '1e2db56',
  'reviewer': 'AI（Claude Opus 5.5）',
  'sample': {'ids': order, 'how': 'content/reviews.json の queue（優先順位で選んだ最初の50問）', 'caution': '無作為抽出ではない。採点の誤りの疑い・複雑な数式と単位の問題に偏っているので、結果を全947問に一般化しない'},
  'method': [
    '問題文と図の説明・図中の文字だけを抜き出し、答え・解説を開く前に解いて記録した（mine/）。数値は Python で計算',
    'そのあとで答え・解説と照合し、解説を全文読んだ（12項目の所見は findings/）',
    '採点エンジンで、正しい別表現（単位の換算・指数表記・有効数字2〜3桁・LaTeX・答えの表記の単位）と誤答（符号・2倍・半分・10倍・選択肢の誤答・典型的な誤答）を機械的に試した',
    '全947問との問題文の重なり（文字3-gram）を調べた。権利の判断はしていない',
  ],
  'limits': [
    'AI の解き直しは、問題を作った AI と同じ見落としをもつおそれがある（独立性は人の確認より弱い）',
    '図は説明文と図中の文字だけで、描画そのもの（位置・向き・目盛り）は見ていない',
    '明瞭さ・難易度・リンクは AI の判断で、確度は低い',
    '権利（出典・独自性・利用許諾）は判断していない',
  ],
  'counts': {'problems': len(order), 'parts': nparts, 'answer_mismatch': 0,
             'grading_inputs_tried': sum(p.get('tried', 0) for p in probe.values()),
             'grading_data_issues_problems': len(DATA), 'engine_findings': len(ENGINE)},
  'engine_findings': ENGINE,
  'items': items,
  'not_fixed': '問題データ・採点エンジンとも修正していない（人の確認との比較が終わるまで保留）',
}
json.dump(rep, open('out/ai-precheck.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(rep['counts'], ensure_ascii=False))

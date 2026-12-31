#!/usr/bin/env python3
"""全問題の解説を機械的に監査する（Phase 1-B・読むだけ。content/ は変えない）

    python3 tools/audit_explanations.py                 docs/explanation_quality_audit.json を書き、要約を表示
    python3 tools/audit_explanations.py --id MEC-ENE-401 1問の所見を表示

重要：これは文章の形から「改善の候補」を拾う検出器で、物理的な正しさは判定しない。
  - 所見はすべて「候補」。人が読んで確かめるまで、誤りと断定しない
  - 人の確認の台帳（content/reviews.json）は読むだけで、状態を変えない
  - 点数は、候補の数と重さから機械的に出した目安（AI の評価であって、人の確認とは別）

分類（ブリーフ Phase 1-B）：
  structural  構造上の問題（設問と解説の対応・答えの明示・図の参照）
  explanation 説明不足（短い・理由がない・誤解への言及がない・前提がない）
  mathematics 数式上の問題候補（変形の飛躍・記号の定義なし）
  physics     物理的な問題候補（法則の適用条件・近似の根拠）
  figure      図の問題候補（図が必要そう・図の説明がない）
  graph       グラフの問題候補（グラフが必要そう・描けと言うのに答えの図がない）
  simulation  シミュレーション連携の問題候補
  human-review 人による確認が必要（physics・mathematics の候補がある、または候補が多い上位レベル）
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_lib import ROOT, load_problems  # noqa: E402

OUT = ROOT / 'docs' / 'explanation_quality_audit.json'
VERSION = 'explanation-audit/1'

# ---------------------------------------------------------------- 文章の分解
MATH = re.compile(r'\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|\$[^$]*\$')
SEC = re.compile(r'(?:^|\n)\s*(?:\\textbf\{)?\((\d+)\)\}?')


def sol_text(p):
    return '\n'.join(b.get('tex', '') for b in p['solutions'][0]['blocks'] if b['type'] == 'text')


def stmt_text(p):
    out = []
    for b in p['statement']['blocks']:
        if b['type'] == 'text':
            out.append(b['tex'])
        elif b['type'] == 'parts':
            out += [it['tex'] for it in b['items']]
    return '\n'.join(out)


def parts_of(p):
    return [it['id'] for b in p['statement']['blocks'] if b['type'] == 'parts' for it in b['items']]


def sections(text):
    """解説を (小問番号, 本文) に分ける。最初の (n) より前は '前文'（考え方など）"""
    # 「(3) は約10%小さく…」のような前の小問への言及で区切らないよう、番号が増えるところだけを見出しとする
    marks, last = [], 0
    for m in SEC.finditer(text):
        if int(m.group(1)) > last:
            marks.append((m.start(), m.end(), m.group(1)))
            last = int(m.group(1))
    out = []
    if not marks:
        return [('全体', text)]
    if marks[0][0] > 0 and text[:marks[0][0]].strip():
        out.append(('前文', text[:marks[0][0]]))
    for i, (s, e, n) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        out.append((n, text[e:end]))
    return out


def prose(t):
    """数式・命令を除いた地の文"""
    t = MATH.sub(' ', t)
    t = re.sub(r'\\[a-zA-Z]+\*?(\{[^{}]*\})?', ' ', t)
    return re.sub(r'[\s{}　]+', '', t)


def maths(t):
    return MATH.findall(t)


# ---------------------------------------------------------------- 記号
GREEK = 'alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Phi Psi Omega'.split()
CONST = {'e', 'g', 'c', 'h', 'k', 'G', 'R', 'pi', 'i', 'd', 'x', 'y', 't', 'n', 'N_A'}   # 物理定数・座標・積分変数など、定義を求めないもの
SYM = re.compile(r'\\(' + '|'.join(GREEK) + r')(?![a-zA-Z])(?:_\{?([A-Za-z0-9\\]+)\}?)?|(?<![\\a-zA-Z])([A-Za-z])(?:_\{([^{}]{1,12})\}|_([A-Za-z0-9]))?')
DEF_WORDS = re.compile(r'(とおく|とおき|とおいて|とすると|とする|とし[，、て]|と書く|と表す|と置く|を表す|とよぶ|と呼ぶ|とあらわす)')


def symbols(math):
    body = re.sub(r'\\(mathrm|text|rm|operatorname)\{[^{}]*\}', ' ', math)   # 単位・文字は除く
    body = re.sub(r'\\(frac|dfrac|tfrac|sqrt|left|right|cdot|times|quad|qquad|therefore|because|displaystyle|boldsymbol|bm|vec|overrightarrow|Delta(?=\s*[A-Za-z]))', ' ', body)
    out = []
    for m in SYM.finditer(body):
        if m.group(1):
            name = '\\' + m.group(1) + ('_' + m.group(2) if m.group(2) else '')
        else:
            sub = m.group(4) or m.group(5)
            sub = re.sub(r'\\(rm|mathrm)\s*', '', sub) if sub else sub
            name = m.group(3) + ('_' + sub.strip() if sub else '')
        out.append(name)
    return out


def base(sym):
    return sym.split('_')[0].lstrip('\\')


# ---------------------------------------------------------------- 検出の語彙
REASON = re.compile(r'考え方|方針|着目|注目|を使う|を用いる|を使えば|を考える|に分けて|ので.{0,20}(使|用い)|ためには|から求める|まず')
WARN = re.compile(r'注意|誤り|まちが|間違|勘違い|ではなく|ではない|混同|しがち|陥りやすい|ありがち|落とし穴|よくある')
LAWISH = re.compile(r'法則|保存|方程式|定理|原理|公式|条件|の式|定義')
LAW_COND = [
    ('力学的エネルギー保存', re.compile(r'力学的エネルギー(が|は)?保存|エネルギー保存則'), re.compile(r'摩擦|なめらか|保存力|非保存力|仕事をしない|仕事は\s*0|仕事は0|抵抗|熱|損失')),
    ('運動量保存', re.compile(r'運動量(が|は)?保存|運動量保存則'), re.compile(r'外力|内力|撃力|水平方向|鉛直方向|短い時間|孤立|力積|分裂|崩壊|静止|衝突')),
]
# 数値の丸め（≒ 7.1×10^-4 など）は対象外。記号の式どうしの近似と「近似」という語だけを見る
APPROX = re.compile(r'近似|(?:≒|\\fallingdotseq|\\approx|\\simeq)\s*(?![-\d.\s]|\\dfrac\{\d|\\frac\{\d)')
APPROX_WHY = re.compile(r'\\ll|\\gg|≪|≫|十分(小さ|大き|短|長|遅|速)|無視|微小|小さいので|小さいとき|として|ので|の範囲')
FIG_WORDS = re.compile(r'斜面|成分|分解|作図|向き|角度|光路|屈折|反射|回路|つり合|ベクトル|軌道|電場|磁場|力線|位置関係|等電位|合成|滑車|糸|ばね')
GRAPH_WORDS = re.compile(r'グラフ|時間変化|[xvaPVT]\s*[-–]\s*[tVxT]\s*グラフ|P-V|PV図|変化の様子|減衰|波形|分布|特性曲線|比例して増え|反比例')
DRAW_GRAPH = re.compile(r'グラフ(を|に)(かけ|描け|かき|描き|示せ|図示)|図示せよ|概形')
BOLD_ANS = re.compile(r'\\boldsymbol|\\textbf\{[^{}]*\$|\\bm\{')


# ---------------------------------------------------------------- 1問の監査
def audit(p, ctx):
    flags = []

    def flag(cat, check, detail, part=None, weight=1):
        flags.append({'category': cat, 'check': check, 'part': part, 'detail': detail, 'weight': weight})

    st, sol = stmt_text(p), sol_text(p)
    level = p['level']
    parts = parts_of(p)
    secs = sections(sol)
    sec_ids = [n for n, _ in secs if n not in ('前文', '全体')]
    graded = {pt['id'] for pt in p['answer']['parts'] if pt.get('grading')}
    figs = p['figures']
    has_ans_fig = any(f.get('role') == 'answer' for f in figs)
    has_q_fig = any(f.get('role') == 'question' for f in figs)
    has_graph = any(f.get('kind') in ('graph', 'waveform', 'state') or f.get('format') == 'sim-plot' for f in figs)

    # 10. 解答と設問の対応（structural）
    if parts:
        # 見出しは行頭のほか、「．(2)」のような文中の区切りや「(1)(2)」のまとめ書きも認める
        covered = set(sec_ids) | set(re.findall(r'(?:(?<=[\n．。）\]\)\}])|^)\s*(?:\\textbf\{)?\((\d+)\)', sol))
        missing = [x for x in parts if x not in covered]
        if missing and len(sec_ids) == 0 and len(parts) > 1:
            flag('structural', 'correspondence', f'解説に小問の見出し (n) がない（小問 {len(parts)} 個）', weight=2)
        elif missing:
            flag('structural', 'correspondence', f'解説に小問 {"・".join(missing)} の見出しがない', weight=2)
        extra = [x for x in sec_ids if x not in parts]
        if extra:
            flag('structural', 'correspondence', f'問題にない小問 {"・".join(extra)} の見出しが解説にある', weight=1)
    unmarked = [n for n, body in secs if n in graded and not BOLD_ANS.search(body)]
    if unmarked:   # 書き方の統一の問題なので、1問につき1件にまとめる
        flag('structural', 'answer-mark', f'小問 {"・".join(unmarked)} の答えが太字（\\boldsymbol）で示されていない（答の枠に出ず、解説内で答えの位置が分かりにくい）', weight=0.5)
    for b in p['solutions'][0]['blocks']:
        if b['type'] == 'figure' and not any(f['id'] == b['ref'] for f in figs):
            flag('structural', 'figure-ref', f'解説が存在しない図 {b["ref"]} を参照している', weight=2)
    for f in figs:
        if not (f.get('alt') or '').strip():
            flag('figure', 'alt', f'図 {f["id"]} に説明文（alt）がない', weight=0.5)

    # 1. 説明不足（explanation）
    min_chars = {0: 25, 1: 30, 2: 40, 3: 50, 4: 60, 5: 70}[level]
    for n, body in secs:
        if n == '前文':
            continue
        pr, mt = prose(body), ''.join(maths(body))
        if len(pr) < min_chars:
            flag('explanation', 'too-short', f'地の文が {len(pr)} 字（レベル{level}の目安 {min_chars} 字未満）', part=n, weight=1)
        if len(mt) > 0 and len(pr) < 0.25 * len(mt) and len(mt) > 120:
            flag('explanation', 'math-dominant', f'数式 {len(mt)} 字に対して地の文が {len(pr)} 字', part=n, weight=0.5)

    # 2. 数式の変形の飛躍（mathematics）：地の文をほとんど挟まずに式が続く・1つの式に等号が多い
    for n, body in secs:
        segs = list(MATH.finditer(body))
        run = 1
        for a, b in zip(segs, segs[1:]):
            gap = prose(body[a.end():b.start()])
            run = run + 1 if len(gap) <= 3 else 1
            if run == 4:
                flag('mathematics', 'chain', '説明をほとんど挟まずに式が4つ以上続く（変形の飛躍の候補）', part=n, weight=1)
                break
        for m in segs:
            eq = len(re.findall(r'(?<![<>\\])=(?!=)', m.group(0)))
            if eq >= 4 and '\\therefore' not in m.group(0):
                flag('mathematics', 'long-equality', f'1つの式に等号が {eq} 個（途中の変形の理由が書かれていない候補）', part=n, weight=0.5)
                break

    # 3. 記号の定義（mathematics）：問題文にない記号が、定義の言葉なしに解説に出てくる
    st_syms = {base(s) for m in maths(st) for s in symbols(m)} | {s for m in maths(st) for s in symbols(m)}
    seen, undefined = set(), []
    for m in MATH.finditer(sol):
        for s in symbols(m.group(0)):
            if s in seen or s in st_syms or base(s) in CONST or s in CONST:
                seen.add(s)
                continue
            seen.add(s)
            after = sol[m.end():m.end() + 30]
            before = sol[max(0, m.start() - 25):m.start()]
            assign = re.match(r'\s*' + re.escape(s.replace('_', '_{').rstrip('{') if False else '') + r'', '')
            is_assign = bool(re.search(r'(^|[\s$])' + re.escape(s.split('_')[0]) + r'[^=]{0,12}=', m.group(0)[:40]))
            if DEF_WORDS.search(after) or re.search(r'を\s*$', before) or is_assign:
                continue
            undefined.append(s)
    if len(undefined) >= 2:
        flag('mathematics', 'undefined-symbol', '問題文にない記号が定義の言葉なしに使われる（図で定義されている場合もある）：' + '・'.join(undefined[:4]) + ('…' if len(undefined) > 4 else ''), weight=0.25 if len(undefined) < 4 else 0.5)

    # 4. 法則の適用条件（physics）
    for name, use, cond in LAW_COND:
        for n, body in secs:
            if use.search(body) and not cond.search(sol) and not cond.search(st):
                flag('physics', 'law-condition', f'「{name}」を使うが、成り立つ条件（{cond.pattern[:24]}…）に触れていない', part=n, weight=1)
                break
    for n, body in secs:
        if APPROX.search(body) and not APPROX_WHY.search(body) and not APPROX_WHY.search(st):
            flag('physics', 'approximation', '近似（≒・≈）を使うが、近似してよい理由が書かれていない', part=n, weight=1)
            break

    # 5. 図が必要（figure）
    if not has_q_fig and not has_ans_fig and len(set(FIG_WORDS.findall(st + sol))) >= 2:
        flag('figure', 'needs-figure', '図がないが、位置関係・向き・成分などを扱う（図があると分かりやすい候補）：' + '・'.join(sorted(set(FIG_WORDS.findall(st + sol)))[:5]), weight=1)

    # 6. グラフが必要（graph）
    if DRAW_GRAPH.search(st) and not has_ans_fig:
        flag('graph', 'draw-without-figure', 'グラフ（図示）を求めるのに、答えの図がない', weight=2)
    elif not has_graph and len(GRAPH_WORDS.findall(st + sol)) >= 2:
        flag('graph', 'needs-graph', 'グラフ・時間変化・分布を扱うが、グラフの図がない：' + '・'.join(sorted(set(GRAPH_WORDS.findall(st + sol)))[:4]), weight=0.5)

    # 7. 解法選択の理由（explanation）
    if level >= 2 and not REASON.search(sol) and not p.get('idea'):
        flag('explanation', 'no-reason', '解法を選んだ理由（考え方・方針・着目点）が書かれていない', weight=1)

    # 8. 典型的な誤解（explanation）
    if level <= 3 and not p['misconceptions'] and not WARN.search(sol):
        flag('explanation', 'no-misconception', '典型的な誤解への言及がない（誤概念のリンクもない）', weight=0.5)

    # 9. 前提となる概念（explanation）
    if not p['laws'] and not LAWISH.search(sol):
        flag('explanation', 'no-prerequisite', '使う法則・前提の概念が解説にもリンク（laws）にもない', weight=0.5)

    # シミュレーション連携（simulation）
    sim = p.get('simulation')
    if sim and 'シミュレーション' not in sol and not any(f.get('format') == 'sim-plot' for f in figs):
        flag('simulation', 'sim-not-referenced', f'シミュレーション {sim["id"]} とつながっているが、解説からは参照していない', weight=0.5)
    if not sim and ctx['topic_sim'].get(p['unit']):
        flag('simulation', 'sim-linkable', f'同じ単元 {p["unit"]} の問題がシミュレーション {ctx["topic_sim"][p["unit"]]} とつながっている（連携できる候補）', weight=0.25)

    # 人による確認（human-review）
    cats = Counter(f['category'] for f in flags)
    weight = sum(f['weight'] for f in flags)
    if cats['physics'] or any(f['check'] == 'correspondence' for f in flags) or (weight >= 6 and level >= 4):
        flag('human-review', 'needs-human', '物理の候補・設問と解説の対応のずれがあるか、候補の多い上位レベルの問題（人が読んで判断する）', weight=0)

    score = max(0, round(100 - 8 * sum(f['weight'] for f in flags)))
    grade = 'A' if score >= 85 else 'B' if score >= 70 else 'C' if score >= 50 else 'D'
    rv = ctx['reviews'].get(p['id'], {})
    return {
        'id': p['id'], 'field': p['field'], 'unit': p['unit'], 'topic': p['topic'], 'level': level,
        'score': score, 'grade': grade,
        'human_review_state': rv.get('state', 'not-in-ledger'),  # 人の確認の台帳の状態（読むだけ。台帳にない問題は not-in-ledger）
        'stats': {'solution_chars': len(sol), 'prose_chars': len(prose(sol)), 'sections': len(sec_ids), 'parts': len(parts),
                  'figures_question': sum(1 for f in figs if f.get('role') == 'question'),
                  'figures_answer': sum(1 for f in figs if f.get('role') == 'answer'),
                  'graphs': sum(1 for f in figs if f.get('kind') in ('graph', 'waveform', 'state') or f.get('format') == 'sim-plot'),
                  'laws': len(p['laws']), 'concepts': len(p['concepts']), 'misconceptions': len(p['misconceptions']),
                  'simulation': (sim or {}).get('id'), 'predict': bool(p.get('predict'))},
        'flags': flags,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--id')
    ap.add_argument('--out', default=str(OUT), help='結果の JSON の書き出し先')
    a = ap.parse_args()
    probs = [p for _, p in load_problems()]
    topic_sim = {}
    for p in probs:
        if p.get('simulation'):
            topic_sim.setdefault(p['unit'], p['simulation']['id'])
    rv_path = ROOT / 'content' / 'reviews.json'
    reviews = json.loads(rv_path.read_text(encoding='utf-8')).get('items', {}) if rv_path.exists() else {}
    ctx = {'topic_sim': topic_sim, 'reviews': reviews}
    if a.id:
        r = audit(next(p for p in probs if p['id'] == a.id), ctx)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    res = [audit(p, ctx) for p in probs]
    by_cat = Counter(); by_check = Counter(); probs_cat = defaultdict(set)
    for r in res:
        for f in r['flags']:
            by_cat[f['category']] += 1; by_check[(f['category'], f['check'])] += 1; probs_cat[f['category']].add(r['id'])
    summary = {
        'problems': len(res),
        'grades': dict(sorted(Counter(r['grade'] for r in res).items())),
        'problems_by_category': {k: len(v) for k, v in sorted(probs_cat.items())},
        'flags_by_category': dict(sorted(by_cat.items())),
        'flags_by_check': {f'{k[0]}/{k[1]}': v for k, v in sorted(by_check.items())},
        'human_review_states': dict(Counter(r['human_review_state'] for r in res)),
    }
    out = {'format': VERSION, 'note': 'AI による機械的な監査。所見はすべて候補で、物理的な正しさは判定しない。人の確認（content/reviews.json）とは別のもので、台帳は変えていない。',
           'summary': summary, 'problems': res}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

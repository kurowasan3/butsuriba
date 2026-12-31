#!/usr/bin/env python3
"""改題した問題だけを検査する（書き込みはしない。v0.7.4 の類題点検 C の改題用）。
    python3 tools/check_rewrite.py ID…
  1. JSON Schema（tools/schema/problem.schema.json）
  2. 内容の検査（tools/validate_content.py の check_problem：図・SVG・概念・法則・シミュレーションの参照など）
  3. 問題文・答え・解説・考え方の数式がすべて KaTeX で描けるか（tools/latex_html.py で HTML にしてから）
  4. 入力用の答え（answer.parts[].grading）を採点エンジン（js/answer.js の parseSpec）が読めるか
  5. 解説に各小問の見出し (n) と、答え（\\boldsymbol か 答：）があるか（縦書き式の答の枠）
  6. 検算スクリプト verify/<ID>.py があり、登録した答えとの照合（anscheck の check）を含み、実行して通るか
問題があれば終了コード 1。data/ も content/choices.json も変えないので、並行して動かしてよい。"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_lib import ROOT, load_knowledge, read  # noqa: E402
import validate_content as VC  # noqa: E402
from latex_html import render  # noqa: E402
from jsonschema import Draft202012Validator  # noqa: E402

ids = [a for a in sys.argv[1:] if not a.startswith('-')]
if not ids:
    sys.exit(__doc__)
K = load_knowledge()
schema = Draft202012Validator(read(ROOT / 'tools/schema/problem.schema.json'))
bad = 0
texts = {}
for pid in ids:
    fs = list((ROOT / 'content/problems').glob(f'*/{pid}/problem.json'))
    if not fs:
        print(f'✗ {pid}：problem.json がない'); bad += 1; continue
    d = fs[0].parent; p = read(fs[0]); errs = []
    errs += [f'Schema {"/".join(map(str, e.path))}: {e.message[:150]}' for e in schema.iter_errors(p)]
    R = VC.Report(); VC.check_problem(d, p, K, R, {})
    errs += R.errors
    ctx = {'id': pid, 'unknown': set(), 'names': {'concept': {}, 'law': {}, 'misconception': {}}}
    def walk(o, path=''):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == 'tex' and isinstance(v, str):
                    texts[f'{pid}{path}'] = render(v, ctx)
                else:
                    walk(v, f'{path}/{k}')
        elif isinstance(o, list):
            for i, v in enumerate(o): walk(v, f'{path}/{i}')
    walk({k: p.get(k) for k in ('statement', 'answer', 'solutions', 'idea')})
    specs = '\n'.join(f'({pt["id"]}) {pt["grading"]}' if pt['id'] != 'main' else pt['grading'] for pt in p['answer']['parts'] if pt.get('grading'))
    if specs:
        r = subprocess.run(['node', '-e', "import('./js/answer.js').then(m=>{try{m.parseSpec(process.argv[1]);}catch(e){console.log(e.message);process.exit(1)}})", specs], cwd=ROOT, capture_output=True, text=True)
        if r.returncode: errs.append(f'grading が読めない：{(r.stdout + r.stderr).strip()[:200]}')
    sol = '\n'.join(b.get('tex', '') for s in p['solutions'] for b in s['blocks'] if b.get('type') == 'text')
    for pt in p['answer']['parts']:
        if pt['id'] != 'main' and not re.search(r'(\\textbf\{\s*\(|<b>\s*\(|^\(|\n\()' + re.escape(pt['id']) + r'\)', sol, re.M):
            errs.append(f'解説に小問 ({pt["id"]}) の見出しがない')
    if '\\boldsymbol' not in sol and '答：' not in sol:
        errs.append('解説に答え（\\boldsymbol{…} か 答：）がない')
    v = ROOT / 'verify' / f'{pid}.py'
    if not v.exists():
        errs.append('verify/ID.py がない')
    else:
        if 'anscheck' not in v.read_text():
            errs.append('verify/ID.py が登録した答えと照合していない（tools/anscheck.py の check）')
        r = subprocess.run([sys.executable, str(v)], cwd=ROOT, capture_output=True, text=True, timeout=120)
        if r.returncode:
            errs.append(f'verify/ID.py が失敗：{(r.stdout + r.stderr).strip()[-400:]}')
    if errs:
        bad += 1; print(f'✗ {pid}'); [print('   ', e) for e in errs]
    else:
        print(f'✓ {pid}')
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
    json.dump(texts, f, ensure_ascii=False)
js = """const k=require('./vendor/katex.min.js');const t=require(process.argv[1]);let n=0;const bad=[];console.warn=()=>{};
const u=s=>s.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
for(const [w,h] of Object.entries(t)) for(const m of h.matchAll(/\\\\\\[([\\s\\S]*?)\\\\\\]|\\$([^$]+)\\$/g)){n++;try{k.renderToString(u(m[1]??m[2]),{throwOnError:true,displayMode:!!m[1],strict:'ignore'})}catch(e){bad.push(w+': '+(m[1]??m[2]).slice(0,60)+' … '+e.message.slice(0,80))}}
console.log(bad.join('\\n'));process.exit(bad.length?1:0)"""
r = subprocess.run(['node', '-e', js, f.name], cwd=ROOT, capture_output=True, text=True)
if r.returncode:
    bad += 1; print('✗ KaTeX で描けない数式：'); print(r.stdout[:3000])
print(f'改題の検査：{len(ids)} 問中 {len(ids) - bad if bad <= len(ids) else 0} 問 OK' if not bad else f'改題の検査：問題あり（{bad}）')
sys.exit(1 if bad else 0)

# 50問の問題文だけを抜き出す（答え・解説は keys/ に分けて保存し、解き直すまで開かない）
import json, sys, re
from pathlib import Path
sys.path.insert(0, 'tools')
import review_lib as RV
from content_lib import load_problems
probs = {p['id']: (d, p) for d, p in load_problems()}
led = RV.load()
out = Path('/root/precheck')
def text(blocks):
    s = []
    for b in blocks:
        if b['type'] == 'text': s.append(b['tex'])
        elif b['type'] == 'parts':
            for it in b['items']: s.append(f"({it['id']}) {it['tex']}")
        elif b['type'] == 'figure': s.append(f"[図 {b.get('ref') or b.get('id')}]")
        else: s.append(json.dumps(b, ensure_ascii=False))
    return '\n'.join(s)
order = []
for q in led['queue']:
    d, p = probs[q['id']]
    figs = [f for f in p['figures'] if f.get('role') == 'question']
    st = f"# {p['id']}（L{p['level']}）\n" + text(p['statement']['blocks'])
    for f in figs:
        st += f"\n[図 {f['id']}] alt: {f.get('alt','')} {f.get('caption','')}"
        svg = Path(d) / (f.get('src') or (f['id'] + '.svg'))
        if svg.exists() and svg.suffix == '.svg':
            # 図の中の文字（ラベル・数値）だけ
            labels = re.findall(r'<text[^>]*>(.*?)</text>', svg.read_text(encoding='utf-8'), re.S)
            st += '\n  図中の文字: ' + ' | '.join(re.sub(r'<[^>]+>', '', l).strip() for l in labels if l.strip())
    (out / 'statements' / f"{p['id']}.md").write_text(st, encoding='utf-8')
    key = {k: p.get(k) for k in ('answer', 'solutions', 'idea', 'level', 'minutes', 'concepts', 'laws', 'misconceptions', 'tags', 'simulation', 'predict', 'provenance', 'topic', 'unit')}
    (out / 'keys' / f"{p['id']}.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding='utf-8')
    order.append(p['id'])
(out / 'order.txt').write_text('\n'.join(order))
print(len(order))

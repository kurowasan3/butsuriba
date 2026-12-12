# 50問と全947問の問題文の重なり（文字3-gram の Jaccard）。権利の判断はしない（内容の重複の有無だけ）
import json, re, sys
sys.path.insert(0, 'tools')
from content_lib import load_problems
def txt(p):
    s = json.dumps(p['statement'], ensure_ascii=False)
    s = re.sub(r'\\[a-zA-Z]+|[{}$\\"\[\]:,]|blocks|type|text|tex|parts|items|id', '', s)
    return re.sub(r'\s+', '', s)
def grams(s): return {s[i:i+3] for i in range(len(s) - 2)}
probs = {p['id']: p for _, p in load_problems()}
G = {i: grams(txt(p)) for i, p in probs.items()}
order = open('/root/precheck/order.txt').read().split()
out = {}
for i in order:
    best = sorted(((len(G[i] & G[j]) / len(G[i] | G[j]), j) for j in probs if j != i), reverse=True)[:3]
    out[i] = [(round(s, 2), j) for s, j in best]
    if best[0][0] >= 0.3: print(i, out[i])
json.dump(out, open('/root/precheck/dups.json', 'w'), ensure_ascii=False, indent=1)
print('max', max(v[0][0] for v in out.values()))

import json, re, sys
sys.path.insert(0, 'tools')
from content_lib import load_problems
NUM = re.compile(r'(?<![\w.])(\d+(?:\.\d+)?)(?:\*10\^\(?(-?\d+)\)?)?')
def sig(lit):
    m = re.fullmatch(r'(\d+)(?:\.(\d+))?', lit)
    if not m: return None
    if m.group(2) is None: return None          # 整数は桁があいまい
    d = (m.group(1) + m.group(2)).lstrip('0')
    return len(d) if d else None
A, B, C = [], [], []
for _, p in load_problems():
    if p['quality']['status'] != 'published': continue
    st = json.dumps(p['statement'], ensure_ascii=False)
    hints = set(re.findall(r'有効数字\s*([1-9１-９])\s*桁', st))
    digits = {}
    for pt in p['answer']['parts']:
        g = pt.get('grading')
        if not g: continue
        for f in re.split(r'\s*;\s*', g):
            body = re.sub(r'^[^：]*：', '', f).strip()
            body = re.sub(r'\s*\[[^\]]*\]\s*$', '', body)
            m = re.fullmatch(r'(\d+(?:\.\d+)?)(?:\*10\^\(?-?\d+\)?)?', body)
            if m and (sg := sig(m.group(1))) or (m and '*10^' in body and (sg := len(m.group(1).replace('.', '').lstrip('0')))):
                digits.setdefault(sg, []).append(f"({pt['id']}) {body}")
    if not hints and len(digits) > 1 and 1 not in digits:
        A.append((p['id'], {k: v for k, v in digits.items()}))
    if len(hints) == 1:
        h = int(list(hints)[0].translate(str.maketrans('１２３４５６７８９', '123456789')))
        off = {k: v for k, v in digits.items() if k != h}
        if off: B.append((p['id'], h, off))
    # 換算定数：問題文が eV・MeV・u・atm などの換算値を決めていて、答えにその単位が出てくる
    defs = re.findall(r'1\s*\\?\s*\\?(?:\\,|\\ )?\s*\\mathrm\{(eV|MeV|keV|u|atm|cal|kWh)\}\s*=\s*([\d.]+\\times10\^\{?-?\d+\}?)', st)
    defs += [('e', x) for x in re.findall(r'e\s*=\s*([\d.]+\\times10\^\{-19\})', st)]
    units = ' '.join(pt.get('grading', '') or '' for pt in p['answer']['parts'])
    if defs and re.search(r'\[(eV|MeV|keV|J|u|kg|atm|Pa|cal|kWh)\b', units):
        C.append((p['id'], defs[:3], re.findall(r'\[([^\]]+)\]', units)[:6]))
print('A 問題文に有効数字の指定がなく、答えの桁数（小数・指数表記）が混在する：', len(A))
for x in A: print('  ', x[0], {k: len(v) for k, v in x[1].items()}, list(x[1].items())[:2])
print('B 問題文の有効数字の指定と、答えの桁数が合わない：', len(B))
for x in B[:40]: print('  ', x[0], '指定', x[1], {k: v[:2] for k, v in x[2].items()})
print('C 問題文が換算値（eV・MeV・e など）を決めていて、答えに換算されうる単位がある：', len(C))
for x in C[:60]: print('  ', x[0], x[1], x[2])

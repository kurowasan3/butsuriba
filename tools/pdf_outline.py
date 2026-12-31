"""PDF にしおり（単元 → 問題）を付ける（tools/export_pdf.mjs から呼ぶ）。
   python3 tools/pdf_outline.py 出力.pdf 分野名 入力1.pdf [入力2.pdf …]（入力をこの順につなぐ）
   各問題の最初のページは、問題名の前に隠した「問題ID」の文字で見つける。単元は data/index.json から。"""
import json, re, sys, pathlib
from pypdf import PdfReader, PdfWriter
dst, subject, *srcs = sys.argv[1:]
root = pathlib.Path(__file__).resolve().parent.parent
idx = json.loads((root / 'data/index.json').read_text())
unit_name = {f['key']: f['name'] for f in idx['fields'] if f['subject'] == subject}
probs = {e['id']: e for e in idx['problems'] if e['f'] in unit_name}
w = PdfWriter()
for s in srcs: w.append(PdfReader(s))
r = w
pat = re.compile(r'\b(' + '|'.join(sorted({k.split('-')[0] for k in probs})) + r')-[A-Z]{3}-\d{3}\b')
first = {}
for i, pg in enumerate(r.pages):
    t = pg.extract_text() or ''
    for m in pat.finditer(t):
        first.setdefault(m.group(0), i)
lost = [k for k in probs if k not in first]
if lost: print(f'しおりを付けられなかった問題 {len(lost)}：{lost[:10]}', file=sys.stderr)
top = w.add_outline_item(subject, 0)
units = {}
for pid, pg in sorted(first.items(), key=lambda x: x[1]):
    e = probs.get(pid)
    if not e: continue
    if e['f'] not in units: units[e['f']] = w.add_outline_item(unit_name[e['f']], pg, parent=top)
    w.add_outline_item(f"{pid}　{e['th']}", pg, parent=units[e['f']])
w.page_mode = '/UseOutlines'
w.add_metadata({'/Title': f'ぶつりば {subject} 問題と解答', '/Author': 'ぶつりば'})
with open(dst, 'wb') as f: w.write(f)

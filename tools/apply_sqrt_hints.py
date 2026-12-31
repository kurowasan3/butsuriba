"""数値のルートの値を問題文に与える（v0.7.4。tools/sqrt_hints.json）。
   問題文の小問（parts）の直前に「必要なら，… を用いてよい．」の text ブロックを1つ入れる（すでにあれば入れ直す）。
   答え・解説・採点は変えない。何度実行しても同じ結果になる。"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MARK = '必要なら，'
hints = json.loads((ROOT / 'tools/sqrt_hints.json').read_text())['hints']
changed = 0
for pid, h in hints.items():
    f = next(ROOT.glob(f'content/problems/*/{pid}/problem.json'))
    p = json.loads(f.read_text())
    blocks = [b for b in p['statement']['blocks'] if not (b.get('type') == 'text' and b.get('tex', '').startswith(MARK))]
    blk = {'type': 'text', 'tex': f'{MARK}{h} を用いてよい．'}
    k = next((i for i, b in enumerate(blocks) if b.get('type') == 'parts'), len(blocks))
    blocks.insert(k, blk)
    if blocks != p['statement']['blocks']:
        p['statement']['blocks'] = blocks
        f.write_text(json.dumps(p, ensure_ascii=False, indent=1) + '\n')
        changed += 1
print(f'{len(hints)} 問のうち {changed} 問の問題文に値を入れました')

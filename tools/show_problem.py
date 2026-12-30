"""問題文・答え・採点欄・解説を端末で読む

    python3 tools/show_problem.py ID…      全部
    python3 tools/show_problem.py ID:s     問題文と答えだけ
    python3 tools/show_problem.py ID:e     解説だけ
"""
import glob, json, sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
for a in sys.argv[1:]:
    i, _, m = a.partition(':')
    f = glob.glob(f'content/problems/*/{i}/problem.json')
    if not f:
        sys.exit(f'{i} が無い')
    p = json.load(open(f[0], encoding='utf-8'))
    print('=====', i, p.get('concepts'))
    if m in ('', 's'):
        for b in p['statement']['blocks']:
            print(b.get('tex') or b.get('ref') or '\n'.join(f"({x['id']}) {x['tex']}" for x in b['items']))
        for x in p['answer']['parts']:
            print('答', x['id'], x['tex'], '|', x.get('grading'))
        for g in p.get('figures') or []:
            print('図', g['src'], g.get('alt'))
    if m in ('', 'e'):
        for sol in p['solutions']:
            print('--', '\n'.join(b.get('tex', '') for b in sol['blocks']))

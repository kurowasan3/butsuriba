import json,sys,re
for i in sys.argv[1:]:
    k=json.load(open(f'keys/{i}.json'))
    print('=====',i)
    for s in k['solutions']:
        for b in s['blocks']:
            t=b.get('tex') or ''
            t=re.sub(r'\\(dfrac|frac)','frac',t); t=re.sub(r'\\(left|right|displaystyle|,|;|quad|qquad)','',t); t=re.sub(r'\s+',' ',t)
            print(t)

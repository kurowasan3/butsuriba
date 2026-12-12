import json,sys
for i in sys.argv[1:]:
    k=json.load(open(f'keys/{i}.json'))
    print('=====',i,'L',k['level'],'min',k['minutes'],'concepts',k['concepts'],'laws',k['laws'],'mc',k['misconceptions'],'sim',(k['simulation'] or {}).get('id') if k['simulation'] else None,'pred',bool(k['predict']),'prov',k['provenance'])
    for p in k['answer']['parts']:
        print(f" ({p['id']}) {p['tex'][:260]} || g: {p.get('grading')} || w: {p.get('wrong')}")
    for s in k['solutions']:
        for b in s['blocks']:
            t=b.get('tex') or json.dumps(b,ensure_ascii=False)
            print('   sol:', t[:int(sys.argv[0] and 700)])

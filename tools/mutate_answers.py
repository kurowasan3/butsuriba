"""検算スクリプトの照合が、誤った答えを本当に落とすかを見る（リポジトリのファイルは変えない）

    python3 tools/mutate_answers.py ID…    登録した答えの欄を1つずつ 1.03 倍し、check が失敗するかを見る。見逃しがあれば終了コード 1

リポジトリ直下で、scipy・sympy の入った Python で実行する。対象は anscheck.check を使う verify/<ID>.py だけ（記述だけの問題は対象外）。
手順は docs/quality/verify-guide.md。
"""
import sys,subprocess,json,os,runpy,io,contextlib
sys.path.insert(0,'tools');import anscheck
def one(pid):
    calls=[];orig=anscheck.check
    anscheck.check=lambda script,items,vals=None,tol=1e-6,skip=None:calls.append((items,vals,tol,skip))
    with contextlib.redirect_stdout(io.StringIO()): runpy.run_path(f'verify/{pid}.py',run_name='__main__')
    anscheck.check=orig;assert len(calls)==1,(pid,'check の呼び出しが',len(calls))
    items,vals,tol,skip=calls[0];real=anscheck.subprocess.run;n=miss=0
    with contextlib.redirect_stdout(io.StringIO()): orig(f'{pid}.py',items,vals,tol,skip)
    base=real(['node','tools/eval_answers.mjs'],input=json.dumps({'id':pid,'sets':[{anscheck._name(k):float(v) for k,v in s.items()} for s in (vals if isinstance(vals,list) else [vals or {}])]}),capture_output=True,text=True)
    for part,key,_ in items:
        F=json.loads(base.stdout)
        for f in F:
            if f['part']==str(part) and key in (f['label'],f['no']): f['values']=[[ (w*1.03 if w else .03) if j==len(v)-1 else w for j,w in enumerate(v)] for v in f['values']]
        class R: returncode=0;stdout=json.dumps(F);stderr=''
        anscheck.subprocess.run=lambda *a,**k:R
        n+=1
        try:
            with contextlib.redirect_stdout(io.StringIO()): orig(f'{pid}.py',items,vals,tol,skip)
            miss+=1;print('見逃し',pid,part,key)
        except AssertionError: pass
        finally: anscheck.subprocess.run=real
    return n,miss,len(skip or {})
if len(sys.argv)<2: sys.exit(__doc__)
if len(sys.argv)==2:
    n,m,k=one(sys.argv[1]);print(sys.argv[1],'欄',n,'見逃し',m,'比べない欄',k);sys.exit(1 if m else 0)
from concurrent.futures import ThreadPoolExecutor
bad=0
for i,o in zip(sys.argv[1:],ThreadPoolExecutor(5).map(lambda i:subprocess.run([sys.executable,__file__,i],capture_output=True,text=True),sys.argv[1:])):
    print((o.stdout or '').strip() if o.stdout.strip() else f'NG {i} '+o.stderr.strip()[-250:]);bad+=o.returncode!=0
sys.exit(1 if bad else 0)

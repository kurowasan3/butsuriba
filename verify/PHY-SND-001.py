# M66-1: decode closed/open tubes from resonance list; coincidence parity conditions
from fractions import Fraction as F
from itertools import product
V=340
obs=[(125,1),(375,2),(625,1),(750,1)]
def series(kind,f1,fmax=2000):
    if kind=='closed': return [f1*(2*m-1) for m in range(1,200) if f1*(2*m-1)<=fmax]
    return [f1*n for n in range(1,200) if f1*n<=fmax]
sols=[]
# brute force: candidate fundamentals on a 0.5 Hz grid up to 800
cands=[F(k,2) for k in range(1,1601)]
for kx,ky in [('closed','open'),('open','closed')]:
    for fx in cands:
        sx=series(kx,fx,760)
        if not sx or sx[0]!=125: continue
        for fy in cands:
            sy=series(ky,fy,760)
            allf=sorted(set(sx)|set(sy))[:4]
            rec=[(int(f) if f==int(f) else f,(f in sx)+(f in sy)) for f in allf]
            if rec==obs: sols.append((kx,fx,ky,fy))
print("solutions (X kind, fX, Y kind, fY):",sols)
for s in sols:
    a=F(V,4)/s[1] if s[0]=='closed' else F(V,2)/s[1]
    b=F(V,4)/s[3] if s[2]=='closed' else F(V,2)/s[3]
    print("a=",a,float(a),"b=",b,float(b))
sx=series('closed',125,5000); sy=series('open',375,5000)
print("common",sorted(set(sx)&set(sy)))
syc=series('closed',F(375,2),5000); print("common after closing Y",sorted(set(sx)&set(syc)))
# parity check, generic
import math
def closed_closed(p,q):  # a/b=p/q, fundamentals V/4a, V/4b: (2m-1)/p == (2n-1)/q
    return any((2*m-1)*q==(2*n-1)*p for m in range(1,60) for n in range(1,60))
def closed_open(p,q):    # closed a, open b, b/a=p/q: (2m-1)/(4a)=n/(2b) -> (2m-1) p = 2 n q
    return any((2*m-1)*p==2*n*q for m in range(1,60) for n in range(1,60))
ok=True
for p in range(1,12):
    for q in range(1,12):
        if math.gcd(p,q)!=1: continue
        ok&= closed_closed(p,q)==(p%2==1 and q%2==1)
        ok&= closed_open(p,q)==(p%2==0)
print("parity rules hold:",ok)

# 登録した答えとの照合（採点欄が無いので、答えの数値・条件を表にして比べる）。共鳴は、口（開端）で圧力変化 0、奥で境界条件を満たす波を振動数の走査で探す
import numpy as np
def _res(kind,L,fmax):                         # 圧力変化 sin(2πfx/V)。奥が開なら圧力変化 0、閉なら圧力変化の傾き 0
    g=(lambda f:np.sin(2*np.pi*f*L/V)) if kind=='open' else (lambda f:np.cos(2*np.pi*f*L/V))
    x=np.arange(.37,fmax,1.); y=g(x); i=np.where(y[:-1]*y[1:]<0)[0]; lo,hi=x[i],x[i+1]
    for _ in range(50): m=(lo+hi)/2; s=g(lo)*g(m)>0; lo,hi=np.where(s,m,lo),np.where(s,hi,m)
    return lo
def _rec(A,B): return [(f,int(np.any(abs(A-f)<1e-6))+int(np.any(abs(B-f)<1e-6))) for f in sorted(set(np.round(np.r_[A,B],6)))][:4]
_len=lambda kind,f1: F(V,f1)/(4 if kind=='closed' else 2)    # 候補の長さ（下で、最低の共鳴が f1 になることも確かめる）
_hit=[]
for kx,ky in product(['closed','open'],repeat=2):            # 両方閉・両方開も含めた総当たり。最低の共鳴は必ず記録にある
    for fy,_ in obs:
        _a,_b=_len(kx,125),_len(ky,fy); _X,_Y=_res(kx,float(_a),900),_res(ky,float(_b),900)
        assert abs(_X[0]-125)<1e-6 and abs(_Y[0]-fy)<1e-6
        if _rec(_X,_Y)==obs: _hit.append((kx,ky,_a,_b))
assert len(_hit)==1; _kx,_ky,_a,_b=_hit[0]
assert (_kx,_ky)==('closed','open')                          # (1) X が閉管、Y が開管
_X,_Y,_Yc=_res('closed',float(_a),20000),_res('open',float(_b),20000),_res('closed',float(_b),20000)
_co=np.array([f for f in _X if abs(_Y-f).min()<1e-6])        # (2) 同時に共鳴する振動数（20 kHz まで全部）
_k=np.arange(1,len(_co)+1); _odd=lambda n: 2*np.arange(1,n+1)-1
_tex=[('1 a',float(_a),0.68,1e-9),('1 b',float(_b),34/75,1e-9),('1 b の近似',round(float(_b),2),0.45,1e-9),
      ('2 同時',_co,375*(2*_k-1),1e-9),('3 X',_X,125*_odd(len(_X)),1e-9),('3 Y',_Yc,375/2*_odd(len(_Yc)),1e-9)]
for _n,_c,_f,_t in _tex: assert np.all(abs(_c-_f)<=_t*abs(_f)),_n        # 名前、計算、答え、ずれの範囲
assert len(_co)==27 and min(abs(_X-f).min() for f in _Yc)>62             # (3) 一致なし（最も近くても 62.5 Hz 離れる）
_rule={'closed':lambda p,q:p%2==1 and q%2==1,'open':lambda p,q:q%2==0}   # (4) 答えの条件（ア）（イ）。q/p=L2/L1
for p,q in product(range(1,16),repeat=2):
    if math.gcd(p,q)>1: continue
    _kk=(2*np.arange(1,4*p+1)-1)*np.pi/(2*p)                             # L1=p の閉管の波数（2周期ぶん）
    for _kind,_g in (('closed',np.cos),('open',np.sin)):
        assert bool(np.any(abs(_g(_kk*q))<1e-9))==_rule[_kind](p,q),(_kind,p,q)
print('PHY-SND-001：答えの数値',len(_tex),'個と、(4) の条件（p,q≦15）に一致。b =',float(_b))

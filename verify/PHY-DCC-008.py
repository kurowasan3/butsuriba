# N33-1: ideal diodes. E1=12V: T node (+12). X: T-10ohm-X, X-R-G. E2=6V: U node(+6): U-10ohm-Y, Y-10ohm-G.
# D1: X->O, D2: Y->O, load O-10ohm-G.  brute force over diode states, check consistency.
import itertools, sympy as sp
def solve(Rv):
    Rv=sp.nsimplify(Rv); res=[]
    for s1,s2 in itertools.product([0,1],repeat=2):
        VX,VY,VO,i1,i2=sp.symbols('VX VY VO i1 i2')
        eqs=[sp.Eq((12-VX)/10, VX/Rv + i1), sp.Eq((6-VY)/10, VY/10 + i2), sp.Eq(i1+i2, VO/10)]
        eqs.append(sp.Eq(VX,VO) if s1 else sp.Eq(i1,0))
        eqs.append(sp.Eq(VY,VO) if s2 else sp.Eq(i2,0))
        so=sp.solve(eqs,[VX,VY,VO,i1,i2],dict=True)[0]
        ok=True
        if s1: ok&= so[i1]>=0
        else: ok&= so[VX]<=so[VO]
        if s2: ok&= so[i2]>=0
        else: ok&= so[VY]<=so[VO]
        if ok: res.append(((s1,s2),so[VO],so[i1],so[i2]))
    return res
for Rv in [1,2,3,4,5,8,30]:
    print(Rv,solve(Rv))
# symbolic boundaries
R=sp.symbols('R',positive=True)
VthX=12*R/(R+10); print('D1 on threshold (VthX=2):',sp.solve(sp.Eq(VthX,2),R))
print('D2 off threshold (X alone gives VO=3):',sp.solve(sp.Eq(VthX*10/(10*R/(R+10)+10),3),R))
# both-on: VO(R) and i2(R) formula
VO=sp.symbols('VO'); vo=sp.solve(sp.Eq((12-VO)/10-VO/R+(6-VO)/10-VO/10, VO/10),VO)[0]
print('both on VO(R)=',sp.factor(vo),' i2=',sp.factor((6-vo)/10-vo/10),' i1=',sp.factor((12-vo)/10-vo/R))

# 登録した答えとの照合（場合分けをせずに解く：O の電位を決めると各ダイオードの電流が決まり、O での電流の和から電位が1つに決まる）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.optimize import brentq
_i1=lambda v,r: max(0.,(12-v)/10-v/r)                       # 導通なら X=O。電流が負になる電位では遮断して 0
_i2=lambda v: max(0.,(6-v)/10-v/10)
def _run(r):                                                # 戻り値：O の電位、D1、D2 の電流。左辺は v について単調減少なので解は1つ
    v=brentq(lambda v:_i1(v,r)+_i2(v)-v/10,0,12,xtol=1e-14,rtol=1e-14); return v,_i1(v,r),_i2(v)
for _r in (.5,1,3,4,8,30):                                  # 元の総当たり（導通・遮断の4通り）は1通りだけが矛盾なく、値も同じ
    _s=solve(_r); assert len(_s)==1 and np.allclose([float(x) for x in _s[0][1:]],_run(_r),atol=1e-9), _r
for _r in (1.,4.,8.):                                       # 電池の供給＝抵抗の消費
    _v,_a,_b=_run(_r); _x=(12-10*_a)*_r/(10+_r); _y=(6-10*_b)/2
    assert abs(12*(12-_x)/10+6*(6-_y)/10-((12-_x)**2+(6-_y)**2+_y**2+_v**2)/10-_x**2/_r)<1e-9
    assert (abs(_x-_v)<1e-9 if _a>0 else _x<=_v) and (abs(_y-_v)<1e-9 if _b>0 else _y<=_v)
_v1,_a1,_b1=_run(1.); assert _a1==0 and _b1>0               # (1) D1 は流れず D2 は流れる
_v4,_a4,_b4=_run(4.); _r2=lambda x: float(f'{x:.1e}')       # 有効数字2桁
check(__file__, [('1','点Oの電位',_v1),('3','D_1の電流',_r2(_a4)),('3','D_2の電流',_r2(_b4)),('4','R→∞でのV_O',_run(1e12)[0])])
_g=np.linspace(.005,60,12000); _on=[_run(x)[1]>1e-12 and _run(x)[2]>1e-12 for x in _g]; _k=np.flatnonzero(_on)
assert np.all(np.diff(_k)==1) and np.all(np.diff([_run(x)[0] for x in _g])>-1e-12)      # (2) 両方流れる範囲はひと続き、(4) 電位は減らない
def _edge(p,q):                                             # 両方流れるかどうかが切り替わる R
    f=lambda x: min(_run(x)[1:])>1e-13; s=f(p)
    for _ in range(50): p,q=((p+q)/2,q) if f((p+q)/2)==s else (p,(p+q)/2)
    return p
_lo,_hi=_edge(_g[_k[0]-1],_g[_k[0]]),_edge(_g[_k[-1]],_g[_k[-1]+1])
_tex=[('2 下限',lambda r:_lo,lambda r:2.0,[0]),('2 上限',lambda r:_hi,lambda r:5.0,[0]),('3 D1',lambda r:_a4,lambda r:3/13,[0]),('3 D2',lambda r:_b4,lambda r:3/65,[0]),
      ('4 R≦2',lambda r:_run(r)[0],lambda r:2,[1e-6,.7,2]),('4 2≦R≦5',lambda r:_run(r)[0],lambda r:9*r/(2*r+5),[2,2.9,4.3,5]),
      ('4 R≧5',lambda r:_run(r)[0],lambda r:6*r/(r+5),[5,7.7,41,1e4])]
for _n,_c,_f,_at in _tex:                                   # 名前、計算、答え、比べる R
    for _r in _at: assert abs(_c(_r)/_f(_r)-1)<1e-8, (_n,_r)
print('PHY-DCC-008：記述の式・数値',len(_tex),'個と一致')

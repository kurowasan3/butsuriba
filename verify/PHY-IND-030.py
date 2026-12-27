# K20222-1 verification: long finite ladder (each rail segment r=2R/3, rungs R), emf E in one rung
# nodal analysis with ideal LED modeled as stiff voltage source Vd (checked conducting: current>0)
import numpy as np, sympy as sp
Rs=sp.symbols('R_inf',positive=True)
print('R_inf (R=1):',sp.solve(sp.Eq(Rs,sp.Rational(4,3)+Rs/(1+Rs)),Rs))
R=1.0; r=2*R/3; Nc=80; n=2*Nc+1; idx=lambda k:k+Nc
def solve(emf, led=None, Vd=0.0, gL=1e9):
    G=np.zeros((2*n,2*n)); I=np.zeros(2*n)
    def add(a,b,res):
        G[a,a]+=1/res; G[b,b]+=1/res; G[a,b]-=1/res; G[b,a]-=1/res
    for k in range(-Nc,Nc):
        add(idx(k),idx(k+1),r); add(n+idx(k),n+idx(k+1),r)
    for k in range(-Nc,Nc+1):
        e=emf.get(k,0.0); t=idx(k); b=n+idx(k); add(t,b,R); I[t]+=e/R; I[b]-=e/R
    add(idx(-Nc),n+idx(-Nc),2*R); add(idx(Nc),n+idx(Nc),2*R)   # terminate with R_inf
    if led is not None:
        t=idx(led); b=n+idx(led); add(t,b,1/gL); I[t]+=gL*Vd; I[b]-=gL*Vd
    g0=n+idx(0); G[g0,:]=0; G[g0,g0]=1; I[g0]=0
    x=np.linalg.solve(G,I); T=x[:n]; B=x[n:]
    V=lambda k:T[idx(k)]-B[idx(k)]
    up=lambda k:(emf.get(k,0.0)-V(k))/R          # rung current bottom->top
    iled=(lambda: gL*(Vd-V(led))) if led is not None else None  # current through LED top->bottom
    return V,up,iled
E=1.0
V,up,_=solve({0:E})
print('I0=',up(0),'(E/2R=0.5)  V_n=',[round(V(k),6) for k in range(5)],' (E/2)3^-n=',[round(0.5/3**k,6) for k in range(5)])
print('V_-n symmetric:',[round(V(-k),6) for k in range(3)])
# LED at rung 0 (same as emf rung) and at rung 1, Vd=0.1E
for led in (0,1,2):
    Vd=0.1
    V2,up2,il=solve({0:E},led=led,Vd=Vd)
    pred=(0.5/3**led - Vd)/(R/2)
    print('LED at rung',led,': LED current',il(),' Thevenin pred',pred,' I0=',up2(0))
# power with LED lit at emf rung: P = E*I0, pred E(E-Vd)/R
V3,up3,il3=solve({0:E},led=0,Vd=0.1); print('P=',E*up3(0),' pred',E*(E-0.1)/R, ' LED I pred (E-2Vd)/R=',(E-0.2)/R, il3())

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_R,_E,_Vd,_x=sp.symbols('R E V_d _x',positive=True); _n=sp.Symbol('n',positive=True)
_par=lambda *z: 1/sum(1/q for q in z); _2r=2*sp.Rational(2,3)*_R
_Ri=[z for z in sp.solve(sp.Eq(_x,_2r+_par(_R,_x)),_x) if z.is_positive][0]          # 1段加えても変わらない抵抗
_V0=_E*_par(_Ri,_Ri)/(_R+_par(_Ri,_Ri)); _k=_par(_R,_Ri)/(_2r+_par(_R,_Ri))          # 領域の中の横木の電圧と、1段ごとの電圧の比
_Vn=_V0*sp.simplify(_k)**_n; _I0=sp.simplify((_E-_V0)/_R); _Rab=sp.simplify(_par(_R,_Ri,_Ri))
_up=sp.simplify((_E-_Vd)/_R); _il=sp.simplify(_up-2*_Vd/_Ri)                         # 両端が V_d のとき：横木の電流と、左右に流れた残り
_vals=[{_R:2.3,_E:7.1,_Vd:1.3,_n:2}, {_R:.71,_E:3.7,_Vd:.29,_n:3}]
check(__file__, [('1','R_∞',_Ri), ('2','V_n',_Vn), ('3','(a)の合成抵抗',_Rab), ('4','電流',_il), ('4','仕事率',_E*_up)], vals=_vals)
# 記述の欄 (2)(3)：横木は磁場に対して左へ動く。(−x)×(+z)=+y なので起電力は上向き
assert np.cross([-1,0,0],[0,0,1])[1]==1
_Bl,_v=sp.symbols('_Bl _v',positive=True); _lit=lambda k_: sp.solve(sp.Eq(_Vn.subs({_n:k_,_E:_Bl*_v}),_Vd),_v)[0]      # k_ 本離れて光り始める速さ
for _s in _vals: _s[_Bl]=1.7*_s[_R]
_desc=[('I_0',_E/(2*_R),_I0), ('(b)',2*_Vd/_Bl,_lit(0)), ('(c) 下限',6*_Vd/_Bl,_lit(1)), ('(c) 上限',18*_Vd/_Bl,_lit(2))]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 節点方程式（161本の横木）と比べる
_c={_R:R,_E:E,_Vd:.1}
assert _ok(up(0),_I0.subs(_c)) and all(_ok(V(s_*k_),_Vn.subs(_c).subs(_n,k_)) for k_ in range(6) for s_ in (1,-1))
assert _ok(-il3(),_il.subs(_c)) and _ok(E*up3(0),(_E*_up).subs(_c))
for _q in (0,1,2):
    _,_,_z=solve({0:E},led=_q,Vd=.1); assert _ok(-_z(),((_Vn-_Vd)/_Rab).subs(_c).subs(_n,_q))      # S から見た起電力 V_n、内部抵抗 R/2

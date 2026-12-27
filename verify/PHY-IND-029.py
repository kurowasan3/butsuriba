# K20202-1: boost converter, CCM/DCM
import numpy as np, sympy as sp
E,D,T,L,R,V=sp.symbols('E D T L R V',positive=True)
# DCM charge balance
Ip=E*D*T/L; t2=L*Ip/(V-E)
sol=sp.solve(sp.Eq(sp.Rational(1,2)*Ip*t2/T, V/R),V)
print('DCM V0 solutions',sol)
Vd=E/2*(1+sp.sqrt(1+2*D**2*R*T/L))
Rb=2*L/(D*(1-D)**2*T)
print('boundary continuity:',sp.simplify(Vd.subs(R,Rb)-E/(1-D)))
num={E:10,D:sp.Rational(1,2),T:20e-6,L:100e-6}
print('Rb',float(Rb.subs(num)),'V(240)',float(Vd.subs(num).subs(R,240)))
# energy ratio
V0=30; print('load energy/cycle',V0**2/240*20e-6,'0.5LIp^2',0.5*100e-6*1.0**2,'ratio',V0/(V0-10))
# time-domain simulation (ideal switch & diode), C=20uF
def sim(Rl,C=20e-6,cycles=3000,dt=2e-8):
    Ee,Dd,Tt,Ll=10,0.5,20e-6,100e-6
    I=0.0;Vc=10.0; steps=int(round(Tt/dt)); on=int(round(Dd*steps))
    rec=[]
    for c in range(cycles):
        for s in range(steps):
            if s<on:
                I+=Ee/Ll*dt; Vc-=Vc/(Rl*C)*dt
            else:
                if I>0:
                    I+=(Ee-Vc)/Ll*dt
                    if I<0: I=0.0
                    Vc+=(I-Vc/Rl)/C*dt
                else:
                    Vc-=Vc/(Rl*C)*dt
            if c==cycles-1: rec.append((I,Vc))
    rec=np.array(rec); return rec
for Rl in [40,240]:
    r=sim(Rl); print('R',Rl,'Vavg',r[:,1].mean(),'Imin',r[:,0].min(),'Imax',r[:,0].max(),'zero-current time us',(r[:,0]==0).sum()*2e-8*1e6)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_v,_i,_r=sp.symbols('_v _i _r',positive=True)
_dI=E*(D*T)/L                                                               # S が閉じている間 L dI/dt=E
_V1=sp.solve(sp.Eq(_dI,(_v-E)*(1-D)*T/L),_v)[0]                             # 開いている間 L dI/dt=E−V0 で元に戻る
_Ia=sp.solve(sp.Eq(_i*(1-D),_V1/R),_i)[0]                                   # ダイオードを通る電気量 = 負荷を通る電気量
_Rb=sp.solve(sp.Eq(_Ia.subs(R,_r),_dI/2),_r)[0]                             # I の最小値が 0 になる R
_V3=[z for z in sol if z.subs({E:10,D:.5,T:2e-5,L:1e-4,R:240})>10][0]       # 不連続の場合：電気量のつり合いの解のうち V0>E
_n={E:10,D:sp.Rational(1,2),T:sp.Rational(20,10**6),L:sp.Rational(100,10**6)}; _n2={**_n,R:240}
_V40,_V240=_V1.subs(_n),_V3.subs(_n2); assert _Rb.subs(_n)>40 and _Rb.subs(_n)<240
_Ip=_dI.subs(_n); _t0=(T*(1-D)).subs(_n)-_n[L]*_Ip/(_V240-10)
_WL,_WR=_n[L]*_Ip**2/2,_V240**2/240*_n[T]
_vals=[{E:7.3,D:.37,T:1.7,L:2.9,R:3.1}, {E:12.1,D:.61,T:2.3,L:.83,R:23.0}]  # 電流が続く場合と途切れる場合
assert _Rb.subs(_vals[0])>3.1 and _Rb.subs(_vals[1])<23
check(__file__, [('1','V_0',_V1), ('1','ΔI',_dI), ('1','Iの平均',_Ia), ('3','V_0',_V3), ('4','境界のR',_Rb.subs(_n)), ('4','R=40ΩのときのV_0',_V40),
                 ('4','R=240ΩのときのV_0',_V240), ('4','Iの最大値',_Ip), ('4','I=0となっている時間',_t0),
                 ('5','コイルのエネルギー',_WL), ('5','負荷で消費されるエネルギー',_WR)], vals=_vals)
# 記述の欄 (2)(5)
_desc=[('R の境界',2*L/(D*(1-D)**2*T),_Rb), ('エネルギーの比',_V3/(_V3-E),(_V3**2/R*T)/(L*_dI**2/2))]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
assert sp.limit(_V3.subs(_n),R,sp.oo)==sp.oo
# 時間を追った計算（C=20 μF なので V0 は少し変動する）と比べる
_a,_b=sim(40),sim(240)
assert _ok(_a[:,1].mean(),_V40,.005) and _ok(_a[:,0].max()-_a[:,0].min(),_Ip,.005) and _ok(_a[:,0].mean(),_Ia.subs({**_n,R:40}),.005) and _a[:,0].min()>0
assert _ok(_b[:,1].mean(),_V240,.005) and _ok(_b[:,0].max(),_Ip) and _ok((_b[:,0]==0).sum()*2e-8,_t0,.01)

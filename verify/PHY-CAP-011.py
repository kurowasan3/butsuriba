# P62-1 浮いた金属板Dを含むコンデンサーの繰り返し操作
from fractions import Fraction as Fr
import sympy as sp
# 単位 C0=1, V=1. C1=3 (上の隙間 d/3), C2=3/2 (下の隙間 2d/3), K2: C=1
C1,C2,C=Fr(3),Fr(3,2),Fr(1)
V=Fr(1)
# 状態：上極板電荷 Qt, D 正味電荷 qD, K2 上極板電荷 qK
Qt=Fr(0); qD=Fr(0); qK=Fr(0)
def energy(phiTop,phiD,phiK):
    return (C1*(phiTop-phiD)**2+C2*phiD**2+C*phiK**2)/2
heat=Fr(0); Wbat=Fr(0)
Vn=[Fr(0)]
phiTop=Fr(0);phiD=Fr(0);phiK=Fr(0)
for n in range(1,40):
    # 操作A: S1 閉 (上=V), S2 開. D 孤立(qD), K2 孤立
    E0=energy(phiTop,phiD,phiK)
    phiD_new=(C1*V+qD)/(C1+C2)
    Qt_new=C1*(V-phiD_new)
    Wb=V*(Qt_new-Qt); Wbat+=Wb
    phiTop,phiD=V,phiD_new; Qt=Qt_new
    heat+=E0+Wb-energy(phiTop,phiD,phiK)
    if n==1: print('after first A: D upper face',-Qt,' lower face',C2*phiD)
    # 操作B: S1 開 (上極板孤立 Qt), S2 閉: D と K2 上極板が同電位
    E0=energy(phiTop,phiD,phiK)
    tot=qD+qK
    # D upper face = -Qt (固定), lower C2*phi, K2 C*phi: -Qt + (C2+C)phi = tot
    phi=(tot+Qt)/(C2+C)
    phiD=phi; phiK=phi; phiTop=phi+Qt/C1
    qD=-Qt+C2*phi; qK=C*phi
    heat+=E0-energy(phiTop,phiD,phiK)
    Vn.append(phi)
    if n<=3: print('n',n,'V_n',phi,' qD',qD,' -C V_n',-C*phi, ' recurrence check',Fr(2,5)+Fr(4,15)*Vn[-2])
Vinf=C1*V/(C1+C2+C)
print('V_40 approx',float(Vn[-1]),' Vinf',Vinf, float(Vinf))
print('closed form n=3:',Fr(6,11)*(1-Fr(4,15)**3),' sim',Vn[3])
print('total heat ~',float(heat),' battery work ~',float(Wbat))
Sig=C1+C2+C
print('theory heat',C1*(C2+C)/Sig/2,float(C1*(C2+C)/Sig/2),' battery',C1*(C2+C)/Sig)
# 一度に両スイッチを閉じた場合: 直列 C1 と (C2+C) を電池で充電 → 熱 = 1/2 Ceq V^2
print('direct heat',C1*(C2+C)/Sig/2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
import numpy as np
from scipy.integrate import solve_ivp
_c,_v,_vn,_n=sp.symbols('C_0 V V_n n',positive=True)
# 1サイクル：D と K2 の上極板の電気量から、電位と電気量の連立方程式を立てて解く（値は C0=V=1 でも文字でもよい）
def _cycle(qd,qk,c,v):
    u,p=sp.symbols('u p')
    p1=sp.solve(sp.Eq(3*c*(p-v)+sp.Rational(3,2)*c*p,qd),p)[0]                    # A：上の極板 v，D の電気量 qd
    qt=sp.expand(3*c*(v-p1)); lower=sp.expand(sp.Rational(3,2)*c*p1)
    s=sp.solve([sp.Eq(3*c*(u-p),qt),sp.Eq(3*c*(p-u)+sp.Rational(3,2)*c*p+c*p,qd+qk)],[u,p],dict=True)[0]   # B：上の極板 qt，D＋K2 の和 qd+qk
    return dict(qt=qt,up=sp.expand(qd-lower),lo=lower,V=sp.expand(s[p]),qd=sp.expand(3*c*(s[p]-s[u])+sp.Rational(3,2)*c*s[p]),qk=sp.expand(c*s[p]),pA=p1)
_first=_cycle(sp.Integer(0),sp.Integer(0),_c,_v)
_next=_cycle(-_c*_vn,_c*_vn,_c,_v)                            # K2 の電圧 V_n，孤立部分の和 0
_sims=[_first]
for _j in range(30): _sims.append(_cycle(_sims[-1]['qd'],_sims[-1]['qk'],_c,_v))
for _r in _sims: assert sp.expand(_r['qd']+_r['qk'])==0 and sp.expand(_r['qd']+_c*_r['V'])==0     # D 全体は −C0 V_n
assert all(sp.expand(b['qt']-a['qt']).subs({_c:1,_v:1})>0 for a,b in zip(_sims,_sims[1:]))        # 操作A のたびに電池から電荷が出る
_p=sp.symbols('_p'); _both=sp.solve(sp.Eq(3*_c*(_p-_v)+sp.Rational(3,2)*_c*_p+_c*_p,0),_p)[0]      # 両方を閉じた場合
assert _ok(_sims[-1]['V'].subs({_v:1}),_both.subs({_v:1}),1e-9)
# 抵抗を入れた過渡の数値積分（C0=V=1）：熱と電池の仕事を別々に積分
def _ode(ops,ra,rb):
    y=np.zeros(3); hs=[]; W=0                                 # 上の極板の電気量、D、K2 の上極板
    for a_,b_ in ops:
        def f(t,z):
            p=(z[0]+z[1])/1.5; u=p+z[0]/3; i=a_*(1-u)/ra; j=b_*(p-z[2])/rb
            return [i,-j,j,ra*i*i+rb*j*j,i]
        z=solve_ivp(f,[0,60*max(ra,rb)],[*y,0,0],method='LSODA',rtol=1e-10,atol=1e-13).y[:,-1]; y=z[:3]; hs.append(z[3]); W+=z[4]
    p=(y[0]+y[1])/1.5; return y,sum(hs),W,y[0]**2/6+.75*p*p+y[2]**2/2
_Hs=[]
for _ra,_rb in [(1,1.7),(2.2,.6)]:
    _y1,*_=_ode([(1,0),(0,1)],_ra,_rb); assert _ok(_y1[2],_first['V'].subs(_v,1)) and _ok(_y1[1],_first['qd'].subs({_v:1,_c:1}))
    for _ops in ([(1,0),(0,1)]*14,[(1,1)]):
        _y,_h,_w,_u=_ode(_ops,_ra,_rb); _Hs.append(_h); assert _ok(_w,_h+_u) and _ok(_y[2],_both.subs(_v,1))
assert max(_Hs)-min(_Hs)<1e-7
# n サイクル後の D の電気量：孤立部分の和 0 と K2 の電気量（容量 C0，電圧 V_n）から
_x=sp.symbols('_x'); _dq=sp.solve(sp.Eq(_x+_c*_vn,0),_x)[0]
_vals=[{_c:1.3,_v:2.7,_vn:.9,_n:2},{_c:.45,_v:1.9,_vn:.37,_n:5}]
_tex=[('1 上面',_first['up'],-_c*_v),('1 下面',_first['lo'],_c*_v),('1 D',_first['qd'],-sp.Rational(2,5)*_c*_v),('4 H',_Hs[0]*_c*_v**2,sp.Rational(15,22)*_c*_v**2)]
for _nm,_a,_f in _tex:                   # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_a).subs(_s),_f.subs(_s)),_nm
check(__file__, [('1','V_1',_first['V']),('2','Dの電気量',_dq),
                 ('2','V_{n+1}',_next['V']),('3','V_nの一般項',lambda s:_sims[int(s[_n])-1]['V'].subs(_v,s[_v])),('3','V_∞',_both)], vals=_vals)

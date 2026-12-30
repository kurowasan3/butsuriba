# N18-1: stepwise / ramp charging of a capacitor, Joule heat and source work
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp, quad
C,V,R,N,T,t=sp.symbols('C V R N T t',positive=True)
# step from (j-1)V/N to jV/N : heat = 1/2 C (V/N)^2 (energy balance), source work = (jV/N)*C V/N
j=sp.symbols('j',integer=True,positive=True)
H=sp.summation(C*(V/N)**2/2,(j,1,N)); W=sp.summation((j*V/N)*C*V/N,(j,1,N))
print('heat',sp.simplify(H),'work',sp.factor(W), 'stored', sp.simplify(W-H))
# discharge in N steps: heat again CV^2/(2N); energy returned to source:
Wret=sp.summation(((j-1)*V/N)*C*V/N,(j,1,N)); print('returned',sp.factor(Wret), 'check', sp.simplify(C*V**2/2 - H - Wret))
# numeric check of step charging with ODE (R=C=V=1, N=4)
def heat_profile(src,Tend):
    f=lambda tt,q:[(src(tt)-q[0])/1.0]
    s=solve_ivp(f,[0,Tend],[0.0],max_step=0.005,rtol=1e-10,atol=1e-12,dense_output=True)
    I=lambda tt:(src(tt)-s.sol(tt)[0])
    return quad(lambda tt:I(tt)**2,0,Tend,limit=2000,points=None)[0]
Nn=4; src=lambda tt: min(int(tt//30)+1,Nn)/Nn
print('step N=4 numeric heat',heat_profile(src,30*Nn+30),'theory',1/(2*Nn))
# ramp 0->V over T then hold. exact heat:
tau=R*C
I1=C*V/T*(1-sp.exp(-t/tau))
H1=sp.integrate(R*I1**2,(t,0,T))
IT=I1.subs(t,T); H2=R*IT**2*tau/2   # after T: exponential decay, heat = 1/2 R I^2 tau
Hr=sp.simplify(H1+H2)
print('ramp heat exact',Hr)
print('leading for T>>RC', sp.limit(Hr*T/(R*C**2*V**2),T,sp.oo))
for Tn in [10,50,200]:
    print(Tn, heat_profile(lambda tt:min(tt/Tn,1.0),Tn+40), float(Hr.subs({R:1,C:1,V:1,T:Tn})), 1/Tn)

# 登録した答えとの照合（採点欄が無いので、答えの式を表にして比べる）
from fractions import Fraction as _Fr
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _run(Rv,Cv,segs,q0=0.):               # segs=(起電力の関数, 時間)。dq/dt=(E−q/C)/R を解き、電源の仕事 ∫EI dt と熱 ∫RI² dt を別々に積分
    y=np.array([q0,0.,0.])
    for e,Td in segs:
        def g(tt,y): i=(e(tt)-y[0]/Cv)/Rv; return [i,e(tt)*i,Rv*i*i]
        y=solve_ivp(g,[0,Td],y,method='LSODA',rtol=1e-10,atol=1e-13).y[:,-1]
    return y
_sets=[(1.7,.6,2.3,5),(.45,1.9,.8,3)]; _n=0          # R、C、V、N（きりの悪い値）
for _R,_C,_V,_N in _sets:
    _tau=_R*_C; _st=lambda lv: [((lambda tt,e=e:e),45*_tau) for e in lv]
    _a=_run(_R,_C,_st([_V])); _b=_run(_R,_C,_st([_V*j/_N for j in range(1,_N+1)]))
    _c=_run(_R,_C,_st([_V*(_N-j)/_N for j in range(1,_N+1)]),_b[0])
    for _y,_q0 in ((_a,0),(_b,0),(_c,_b[0])): assert abs(_y[1]-_y[2]-(_y[0]**2-_q0**2)/2/_C)<1e-7      # 仕事＝エネルギーの増加＋熱
    _lead=sp.limit(Hr*T/(R*C**2*V**2),T,sp.oo)       # (4) 厳密な熱の RC/T の1次の係数
    _TT=300*_tau; _d=_run(_R,_C,[(lambda tt:_V*tt/_TT,_TT),(lambda tt:_V,45*_tau)])
    _tex=[('1 W',_a[1],_C*_V**2),('1 H',_a[2],_C*_V**2/2),('2 W',_b[1],(_N+1)/(2*_N)*_C*_V**2),('2 H',_b[2],_C*_V**2/(2*_N)),
          ('3 熱',_c[2],_C*_V**2/(2*_N)),('3 戻る',-_c[1],(_N-1)/(2*_N)*_C*_V**2),
          ('4 H',float(_lead)*_R*_C**2*_V**2/_TT,_R*_C**2*_V**2/_TT)]
    for _m,_x,_f in _tex: assert _ok(_x,_f), _m      # 名前、計算、答え
    assert _ok(_d[2],float(Hr.subs({R:_R,C:_C,V:_V,T:_TT}))) and .99/300<1-_d[2]/_tex[6][2]<1.01/300      # 厳密な熱は、1次の式より RC/T の割合だけ小さい
# (5) 熱/静電エネルギー ≦1%。段の数は1つずつ数える
_h=lambda nn: 2*sum((_Fr(1,nn)*_Fr(jj,nn)-(_Fr(jj,nn)**2-_Fr(jj-1,nn)**2)/2 for jj in range(1,nn+1)),_Fr(0))
_okN=[nn for nn in range(1,140) if _h(nn)<=_Fr(1,100)]; assert _okN==list(range(_okN[0],140))
_tex5=[('5 N',_okN[0],100),('5 T/RC',2*float(_lead)/.01,200)]
for _m,_x,_f in _tex5: assert _ok(_x,_f), _m
_Tex=brentq(lambda s:float(2*Hr.subs({R:1,C:1,V:1,T:s}))-.01,50,400); assert 198.9<_Tex<199.1       # 近似しないと約 199RC（ずれは RC/T の程度）
print('PHY-CAP-003：答えの式',len(_tex)+len(_tex5),'個と一致。近似しない T/RC =',_Tex)

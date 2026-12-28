# N69-1: recoil-distance method with unknown zero offset; Doppler at 60 deg
import numpy as np, sympy as sp
c=3.0e8; E0=1.4340; E60=1.4388
v=c*(E60/E0-1)/np.cos(np.pi/3); print('v=',v)
# exact formula E = E0/(1 - v cos/c)
print('v exact-formula',c*(1-E0/E60)/0.5)
x1,x2,f1,f2=0.10e-3,0.26e-3,0.25,0.0625
x0,L=sp.symbols('x0 L',positive=True)   # L = vT
s=sp.solve([sp.Eq(sp.Rational(1,4),2**(-(sp.Rational(1,10)+x0)/L)), sp.Eq(sp.Rational(1,16),2**(-(sp.Rational(26,100)+x0)/L))],[x0,L],dict=True)
print(s)
L=0.08e-3; print('T=',L/2.0e6, ' with v computed',L/v)
# Monte Carlo
rng=np.random.default_rng(1); T=4.0e-11; vv=2.0e6; tau=T/np.log(2)
t=rng.exponential(tau,1000000)
for x in [0.10e-3,0.26e-3]:
    d=x+0.06e-3; print(x*1e3,'mm -> unshifted frac',np.mean(t>d/vv))

# ---- new (4): optimal stopper distance for precision of T ----
u,df,Ts,vs,ds=sp.symbols('u delta_f T v d',positive=True)
f=sp.exp(-ds*sp.log(2)/(vs*Ts))
dfdT=sp.diff(f,Ts)
rel=sp.simplify(df/(sp.Abs(dfdT)*Ts))   # deltaT/T
rel_u=sp.simplify(rel.subs(ds,u*vs*Ts/sp.log(2)))
print('deltaT/T =',rel_u,'  target delta_f*e^u/u ->',sp.simplify(rel_u-df*sp.exp(u)/u))
g=u*sp.exp(-u); crit=sp.solve(sp.diff(g,u),u); print('critical u:',crit,' g max',g.subs(u,1))
print('optimal d = v T/log2; f there =',sp.exp(-1),' min rel err = e*df')
# Monte Carlo: simulate counting with binomial noise of fixed size not needed; numeric scan of rel error
us=np.linspace(0.05,6,2000); r=np.exp(us)/us; print('numeric argmin u =',us[np.argmin(r)],' min=',r.min(),' e=',np.e)
print('optimal d for vT=0.080mm:',0.080/np.log(2),'mm')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_sig=lambda x,n: float(f'{float(x):.{n-1}e}')
_lam,_t,_F,_dl=sp.symbols('lambda t f δ',positive=True)
_sv=sp.simplify(sp.integrate(_lam*sp.exp(-_lam*_t),(_t,ds/vs,sp.oo)).subs(_lam,sp.log(2)/Ts))    # 板に着くまで崩壊しない割合
_tau=sp.integrate(_t*_lam*sp.exp(-_lam*_t),(_t,0,sp.oo)).subs(_lam,sp.log(2)/Ts)                 # 平均寿命
_re=sp.simplify(_dl*_F/(Ts*sp.diff(_sv,Ts)))                        # δf=|df/dT|δT。採点器は δf を δ×f と読む
_reu=sp.simplify(_re.subs(ds,u*vs*Ts/sp.log(2)))
_do=sp.solve(sp.diff(sp.log(_re),ds),ds); assert len(_do)==1; _do=_do[0]
_vv=c*(E60/E0-1)/np.cos(np.pi/3)
_Lm=float((.26-.10)/(np.log(.25/.0625)/np.log(2))); _x0=float(_Lm*np.log(1/.25)/np.log(2)-.10)          # mm。割合の比と値から
_Tv,_Tr=_Lm*1e-3/_vv,_Lm*1e-3/2.0e6; assert _sig(_Tv,2)==_sig(_Tr,2)     # v を丸めても丸めなくても同じ
check(__file__, [('1','v',_sig(_vv,2)), ('3','T',_sig(_Tv,2)), ('3','x_0',_sig(_x0,2)), ('4','(i) δT/T',_reu), ('4','(ii) d',_do)],
      vals=[{_dl:.013,_F:.37,u:.7,vs:1.9,Ts:2.3}, {_dl:.021,_F:.52,u:2.4,vs:3.7,Ts:.81}])
_tex=[('4 u',sp.log(2)*_do/(vs*Ts),1), ('4 f',_sv.subs(ds,_do),sp.exp(-1)), ('4 最小値/δf',_re.subs(ds,_do)/(_dl*_F),sp.E), ('4 τ',_tau,Ts/sp.log(2)),
      ('4 vτ',vs*_tau,_do)]                                         # 名前、計算、答え
for _n,_c,_a in _tex:
    for _s in ({vs:1.9,Ts:2.3},{vs:3.7,Ts:.81}): assert abs(float(sp.sympify(_c/_a).subs(_s))-1)<1e-9, _n
_g=sp.lambdify(u,_reu/(_dl*_F)); _y=_g(np.linspace(.01,12,2000)); _i=np.argmin(_y)       # d が小さすぎても大きすぎても誤差は大きい
assert 0<_i<1999 and np.all(np.diff(_y[:_i+1])<0) and np.all(np.diff(_y[_i:])>0) and abs(_y[_i]/np.e-1)<1e-4 and _y[0]>50 and _y[-1]>5000
assert abs(E0*(1+_vv/c*np.cos(np.pi/2))-E0)<1e-12 and E60>E0        # P では同じエネルギー、Q では飛行中の線が高い
for _x,_f in ((.10,.25),(.26,.0625)): assert abs(np.mean(t>(_x+_x0)*1e-3/2.0e6)-_f)<.002     # モンテカルロ（T=4.0e-11 s）
print('PHY-NUC-009：答えの式',len(_tex),'個と一致','  v,T,x0 =',_vv,_Tv,'(v を丸めると',_Tr,')',_x0)

# M47-1: open vs sealed hot-air balloon in isothermal atmosphere
import sympy as sp, numpy as np
from scipy.optimize import brentq
V,W,T0,T,rho0,P0,g,dw=sp.symbols('V W T0 T rho0 P0 g Delta_w',positive=True)
rhoh=sp.symbols('rho_h',positive=True)
T1=sp.solve(sp.Eq(rho0*V*(1-T0/T),W),T)[0]; print('T1',sp.simplify(T1))
rh=sp.solve(sp.Eq(rhoh*V*(1-T0/T),W),rhoh)[0]; print('rho_h',sp.simplify(rh))
# sealed: inner mass
min_=rh*T0/T*V
# sealed after cooling: weight unchanged -> balance unchanged
print('sealed balance residual',sp.simplify(rh*V-(W+min_)))
# small-change approx: drho = -(rho0 g/P0) rho dh
k=rho0*g/P0
dh_closed=sp.simplify((dw/V)/(k*rh)); dh_open=sp.simplify((rh*dw/W)/(k*rh))
print('dh_closed',dh_closed,' dh_open',dh_open,' ratio',sp.simplify(dh_open/dh_closed))
# exact numeric check with exponential atmosphere
vals=dict(V=2000.,W=600.,T0=280.,T=380.,rho0=1.20,P0=1.0e5,g=9.8,dw=5.0)
Vn,Wn,T0n,Tn,r0,P0n,gn,dwn=[vals[x] for x in ['V','W','T0','T','rho0','P0','g','dw']]
kk=r0*gn/P0n
rho=lambda h: r0*np.exp(-kk*h)
# open equilibrium
h_open0=brentq(lambda h: rho(h)*Vn*(1-T0n/Tn)-Wn,0,2e4)
h_open1=brentq(lambda h: rho(h)*Vn*(1-T0n/Tn)-(Wn-dwn),0,2e4)
rh_n=rho(h_open0); mi=rh_n*T0n/Tn*Vn
h_cl1=brentq(lambda h: rho(h)*Vn-(Wn-dwn+mi),0,2e4)
print('h0',h_open0,'open rise',h_open1-h_open0,'closed rise',h_cl1-h_open0)
sub={V:Vn,W:Wn,T0:T0n,T:Tn,rho0:r0,P0:P0n,g:gn,dw:dwn}
print('formula open',float(dh_open.subs(sub)),'closed',float(dh_closed.subs(sub)))
print('ratio exact',(h_open1-h_open0)/(h_cl1-h_open0),'formula',Tn/(Tn-T0n))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{V:2130,W:610,T0:283,T:391,rho0:1.21,P0:1.013e5,g:9.81,'P_h':8.7e4,'rho':.93,'Delta':.013,'h':7.1,'w':3.7},
       {V:870,W:190,T0:271,T:352,rho0:1.32,P0:9.7e4,g:9.79,'P_h':7.9e4,'rho':1.07,'Delta':.021,'h':4.3,'w':1.9}]
_rho,_Ph,_D,_h,_w,_q=sp.symbols('rho P_h Delta h w _q')     # 採点器は Δh を Δ×h、Δw を Δ×w と読む
_dr=sp.solve(sp.Eq(_q*P0/rho0,-_rho*g*_D*_h),_q)[0]        # 等温なので ΔP=Δρ·P0/ρ0、静水圧のつり合い ΔP=-ρgΔh
_k=sp.simplify(-_dr/(_rho*_D*_h)); _at=rho0*sp.exp(-_k*_h); _h0=sp.log(rho0/rh)/_k      # 高さ h の密度と、(2) の高さ
_rise=lambda F: (-sp.diff(F,_q)/sp.diff(F,_h)).subs(_q,0).subs(_h,_h0)*_D*_w             # つり合いの式 F(h,Δw)=0 を微分する
_hop=_rise(_at*V*(1-T0/T)-(W-_q)); _hcl=_rise(_at*V-(W-_q+min_))                         # 開：中の密度は外の T0/T 倍／閉：中の質量は一定
_pin=sp.solve(sp.Eq(_q/T0,_Ph/T),_q)[0]                    # 体積・質量が一定
check(__file__, [('2','ρ_h',rh), ('3','圧力',_pin), ('4','Δρ',_dr), ('5','Δh_2',_hop)], vals=_vals)
_tex=[('1 境目の温度',T1,rho0*V*T0/(rho0*V-W)), ('5 Δh_1',_hcl,P0*_D*_w/(rho0*g*W)*(T-T0)/T)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    _F=sp.lambdify(T,(rho0*V*(1-T0/T)-W).subs({a:b for a,b in _s.items() if a!=T}))      # (1) 地表での上向きの合力：境目より高温のときだけ正
    _lim=float(_tex[0][2].subs(_s)); assert all((_F(a)>0)==(a>_lim) for a in np.linspace(200,2000,3001))
    assert _s[T]>_lim
assert sp.simplify(rh*V-(W+min_))==0                       # (3) 中の質量が一定なので、冷えてもつり合ったまま
_dw=.01                                                    # 指数関数の大気で厳密に解いた上昇量（Δw が小さいとき）
_e2=brentq(lambda h: rho(h)*Vn*(1-T0n/Tn)-(Wn-_dw),0,2e4)-h_open0; _e1=brentq(lambda h: rho(h)*Vn-(Wn-_dw+mi),0,2e4)-h_open0
_sn={**sub,_D:1,_w:_dw}
assert _ok(_e2,_hop.subs(_sn),1e-4) and _ok(_e1,_tex[1][2].subs(_sn),1e-4)
assert _ok(h_open1-h_open0,dh_open.subs(sub),1e-2) and _ok(h_cl1-h_open0,dh_closed.subs(sub),1e-2)

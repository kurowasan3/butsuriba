# P90-1: レーザー減速とゼーマン減速器（共鳴条件を保つ磁場分布）とエネルギー収支
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
h=6.63e-34; M=3.82e-26; lam=589e-9; c=3.00e8; V=6.0e2; nmax=3.0e7; kap=9.27e-24
dv=h/(M*lam); N=V/dv; amax=nmax*dv; a=amax/2; L=V**2/(2*a); B0=h*V/(kap*lam)
print('dv',dv,'N',N,'amax',amax,'L',L,'B0',B0)
# 記号: 共鳴 νL(1+v/c)=ν0+κB/h, νL=ν0 → B=h ν0 v/(κ c)=h v/(κ λ)
x,Vs,As=sp.symbols('x V a',positive=True)
v=sp.sqrt(Vs**2-2*As*x); print('B(x)/B0 =',sp.simplify(v/Vs))
# エネルギー収支: 吸収 hνL, 放出平均 hν0+κB, 差 = hνL v/c, 運動エネルギー減少 M v dv = h v/λ
nu0=sp.symbols('nu0',positive=True); vv,B,kk,hh,cc=sp.symbols('v B kappa h c',positive=True)
Bres=sp.solve(sp.Eq(nu0*(1+vv/cc),nu0+kk*B/hh),B)[0]
print('emit-absorb - h v/λ =',sp.simplify((hh*nu0+kk*Bres-hh*nu0)-hh*vv*nu0/cc))
# シミュレーション: 原子は |共鳴ずれ| < 許容幅 のときのみ率 nmax で減速（離散キックを連続化）
tol=0.5  # m/s 相当の速度許容幅
def run(vin):
    def f(t,y):
        xx,vv_=y
        vres=V*np.sqrt(max(0,1-xx/L)) if xx<L else 0
        acc=-amax if abs(vv_-vres)<tol else 0
        return [vv_,acc]
    s=solve_ivp(f,[0,0.05],[0,vin],max_step=2e-6,events=lambda t,y:y[0]-1.2*L)
    return s
for vin in [600.0,450.0,650.0]:
    s=run(vin); xs,vs=s.y
    # 減速が始まる位置
    idx=np.argmax(vs<vin-1.0) if (vs<vin-1.0).any() else None
    print('vin',vin,'start decel x',xs[idx] if idx else None,'theory',L*(1-(vin/V)**2) if vin<=V else 'never','final v at L',np.interp(L*0.999,xs,vs))

# 登録した答えとの照合（運動量・エネルギーの保存と共鳴の条件を1回ごとに解く）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_h,_M,_la,_c,_v,_dv,_B,_kp,_x,_L,_V,_a,_B0=sp.symbols('h M lambda c v D B kappa x L V a B_0',positive=True)
_mu=sp.symbols('mu',real=True)
_iso=sp.integrate(_h/_la*_mu/2,(_mu,-1,1)); assert _iso==0       # 等方的な放出の反跳（x 成分）の平均
_D=sp.solve(_M*_v-_h/_la-_iso-_M*(_v-_dv),_dv)[0]                # 吸収1回：光子の運動量は −x 向き h/λ
_res=sp.solve(_c/_la*(1+_v/_c)-(_h*_c/_la+_kp*_B)/_h,_B)[0]      # ν_L=ν0=c/λ の共鳴の条件から B(v)
_vx=sp.sqrt(_V**2-2*_a*_x).subs(_a,sp.solve(_V**2-2*_a*_L,_a)[0])  # x=L で止まる等加速度運動
_Bx=_B0*sp.simplify(_res.subs(_v,_vx)/_res.subs(_v,_V))
_dK=sp.diff(_M*_v**2/2-_M*(_v-_dv)**2/2,_dv).subs(_dv,0)*_D      # Δv≪v の1次
assert sp.simplify((_h*_c/_la+_kp*_res)-_h*_c/_la-_dK)==0        # 放出の平均−吸収＝失う運動エネルギー
_n={_h:6.63e-34,_M:3.82e-26,_la:589e-9,_V:6.0e2,_v:6.0e2,_kp:9.27e-24}
_r2=lambda x: float(f'{x:.1e}')
_dn=float(_D.subs(_n)); _N=6.0e2/_dn; _am=3.0e7*_dn; _Ln=6.0e2**2/(2*_am/2); _Bn=float(_res.subs(_n))
print('丸める前：N',_N,'a_max',_am,'L',_Ln,'B0',_Bn)
assert _r2(6.0e2/2.95e-2)==_r2(_N) and _r2(3.0e7*2.95e-2)==_r2(_am) and _r2(6.0e2**2/8.8e5)==_r2(_Ln)      # 途中で丸めても同じ
_sets=[{_h:1.3,_M:.71,_la:.37,_v:2.3,_x:.47,_L:1.19,_B0:.83},{_h:.57,_M:2.9,_la:1.7,_v:.61,_x:1.03,_L:3.1,_B0:1.9}]
check(__file__, [('1','Δv',_D),('2','N',_r2(_N)),('2','a_max',_r2(_am)),('3','L',_r2(_Ln)),('3','B(x)',_Bx),('3','B_0',_r2(_Bn)),
                 ('5','失う運動エネルギー',_dK)], vals=_sets)
# (4) 1回ずつの反跳で追う：共鳴（ずれ w 以内）なら毎秒 n_max 回だけ Δv ずつ遅くなる。g は a/a_max
def _run(v0,g,w=.3):
    L_=6.0e2**2/(2*g*_am); t_=1/3.0e7; p=0.; u=v0; st=None
    for _ in range(200000):
        if p>=L_ or u<5: break
        if abs(u-6.0e2*np.sqrt(1-p/L_))<w: u-=_dn; st=p if st is None else st
        p+=u*t_
    return (None if st is None else st/L_),p/L_,u                # 減速の始まり、最後の位置（÷L）、最後の速さ
_tex=[]
for _v1 in (450.,237.):
    _s=_run(_v1,.5); assert _s[2]<20                             # 曲線に沿って L の近くで止まる
    _tex.append(('4 減速の始まり x1/L',_s[0],1-_v1**2/6.0e2**2,3e-3))
assert _run(650.,.5)[0] is None and _run(650.,.5)[2]==650.       # V より速い原子は共鳴しない
assert _run(450.,1.2)[2]>400                                     # a>a_max の設計では取り残される
_tex+=[('3 B0 の式',float(_res.subs(_n)),6.63e-34*6.0e2/(9.27e-24*589e-9),1e-9)]
for _m,_q,_w,_t in _tex: assert abs(_q-_w)<=_t*abs(_w), (_m,_q,_w)
print('PHY-PHO-007：記述の式',len(_tex),'個と一致')

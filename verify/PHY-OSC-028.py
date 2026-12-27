# K20151-1 verification
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
th,g,l,W=sp.symbols('theta g ell Omega',positive=True)
f=-g/l*sp.sin(th)+W**2*sp.sin(th)*sp.cos(th)   # theta'' in rotating frame
eq=sp.solve(sp.Eq(f,0),th); print('equilibria:',eq)
w2_low=sp.simplify(-sp.diff(f,th).subs(th,0)); print('omega^2 (theta0=0):',w2_low)
th0=sp.acos(g/(l*W**2)); w2_up=sp.simplify(-sp.diff(f,th).subs(th,th0)); print('omega^2 upper:',w2_up, ' = W^2 sin^2? ',sp.simplify(w2_up-W**2*sp.sin(th0)**2))
print('omega=Omega lower:',sp.solve(sp.Eq(w2_low,W**2),W))
print('omega=Omega upper:',sp.solve(sp.Eq(w2_up,W**2),W))
# numeric: g=9.8,l=1, Omega=sqrt(g/2l), a=0.01
gn,ln=9.8,1.0
def run(Wn,a=0.01,T=None):
    def rhs(t,y): return [y[1], -gn/ln*np.sin(y[0])+Wn**2*np.sin(y[0])*np.cos(y[0])]
    T=T or 40/ Wn
    s=solve_ivp(rhs,[0,T],[a,0],rtol=1e-11,atol=1e-13,dense_output=True,max_step=0.01)
    t=np.linspace(0,T,20001); th_,thd=s.sol(t)
    X=ln*np.sin(th_)*np.cos(Wn*t); Y=ln*np.sin(th_)*np.sin(Wn*t)
    vx=np.gradient(X,t); vy=np.gradient(Y,t)
    sp_=np.hypot(vx,vy)
    Fperp=2*1.0*Wn*ln*thd*np.cos(th_)   # m=1 ; d(m rho^2 Omega)/dt / rho
    return t,X,Y,sp_[5:-5],Fperp
Wn=np.sqrt(gn/(2*ln)); a=0.01
t,X,Y,spd,F=run(Wn,a)
r=np.hypot(X-a*ln/2,Y)
print('circle radius range:',r.min(),r.max(),' expected',a*ln/2)
print('speed range:',spd.min(),spd.max(),' expected aℓΩ=',a*ln*Wn)
print('max Fperp:',np.abs(F).max(),' expected m a g=',a*gn)
# general case Omega=0.5*Omega_c
Wn=0.5*np.sqrt(gn/ln); wn=np.sqrt(gn/ln-Wn**2)
t,X,Y,spd,F=run(Wn,a,T=200)
print('general: speed min/max',spd.min(),spd.max(),' expected',a*ln*min(Wn,wn),a*ln*max(Wn,wn))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_t,_a,_m,_w,_b=sp.symbols('_t a m omega _b',positive=True)
_q=sp.Function('_q')(_t); _x,_y=l*sp.sin(_q)*sp.cos(W*_t),l*sp.sin(_q)*sp.sin(W*_t)
_L=_m/2*(_x.diff(_t)**2+_y.diff(_t)**2+sp.diff(l*sp.cos(_q),_t)**2)+_m*g*l*sp.cos(_q)      # 床から見たラグランジアン
_qq=sp.solve((sp.diff(sp.diff(_L,_q.diff(_t)),_t)-sp.diff(_L,_q)).subs(_q.diff(_t,2),_b),_b)[0]
_qq=sp.simplify(_qq.subs(_q,th))                             # θ の加速度
_c=sp.symbols('_c'); _cs=sp.solve(sp.expand(_qq*l/sp.sin(th)).subs(sp.cos(th),_c),_c)[0]       # sinθ≠0 のつり合い
_k=sp.simplify(-sp.diff(_qq,th)); _lo,_up,_pi=_k.subs(th,0),sp.simplify(_k.subs(th,sp.acos(_cs))),_k.subs(th,sp.pi)
_W3=sp.solve(sp.Eq(_lo,W**2),W)[0]
_X=lambda w,O: (_a*l*sp.cos(w*_t)*sp.cos(O*_t),_a*l*sp.cos(w*_t)*sp.sin(O*_t))              # 床から見た軌跡
_x4,_y4=_X(W,W); _Tp=2*sp.pi/W
_cx,_cy=[sp.simplify(sp.integrate(_z,(_t,0,_Tp))/_Tp) for _z in (_x4,_y4)]
_R=sp.sqrt(sp.simplify((_x4-_cx)**2+(_y4-_cy)**2)); assert not _R.has(_t)                   # 中心からの距離が一定 = 円
_v4=sp.sqrt(sp.simplify(sp.diff(_x4,_t)**2+sp.diff(_y4,_t)**2)); assert not _v4.has(_t)      # 速さも一定
_rho=_a*l*sp.cos(W*_t); _F=sp.simplify(sp.diff(_m*_rho**2*W,_t)/_rho)                       # 角運動量の変化 = 力のモーメント
_Fm=sp.Abs(_F.subs(_t,sp.pi/2/W)).subs(W,_W3)
_vals=[{g:9.8,l:1.3,'l':1.3,_a:.07,_m:.6,W:1.1,_t:.7,th:.4}, {g:9.8,l:.57,'l':.57,_a:.12,_m:1.9,W:3.7,_t:1.6,th:2.1}]      # どちらも Ω<Ωc（ω>Ω と ω<Ω）
check(__file__, [('3','Ω',_W3), ('4','中心',(_cx,_cy)), ('4','半径',_R), ('6','F の最大値',_Fm)], vals=_vals)
_v5=lambda ph: sp.sqrt(sum(sp.diff(_z,_t)**2 for _z in _X(_w,W))).subs(_t,ph/_w)
_tex=[('1 運動方程式',_m*l*_qq,-_m*g*sp.sin(th)+_m*l*W**2*sp.sin(th)*sp.cos(th)), ('1 cosθ0',_cs,g/(l*W**2)), ('2 ω（Ω<Ωc）',sp.sqrt(_lo),sp.sqrt(g/l-W**2)),
      ('4 速さ aℓΩ',_v4,_a*l*W), ('4 速さ',_v4.subs(W,_W3),_a*sp.sqrt(g*l/2))]
_tex+=[('5 最大',sp.Max(_v5(0),_v5(sp.pi/2)).subs(_w,sp.sqrt(_lo)),_a*l*sp.Max(W,sp.sqrt(_lo))), ('5 最小',sp.Min(_v5(0),_v5(sp.pi/2)).subs(_w,sp.sqrt(_lo)),_a*l*sp.Min(W,sp.sqrt(_lo)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in ({g:9.8,l:1.3,W:3.9},{g:9.8,l:.57,W:7.1}):         # Ω>Ωc
    assert _ok(sp.sqrt(W**2-g**2/(l**2*W**2)).subs(_s),sp.sqrt(_up).subs(_s)), '2 ω（Ω>Ωc）'
    assert _ok((W*sp.sin(sp.acos(_cs))).subs(_s),sp.sqrt(_up).subs(_s)), '2 Ω sinθ0'
    assert _lo.subs(_s)<0<_up.subs(_s) and _pi.subs(_s)<0 and _up.subs(_s)<(W**2).subs(_s)      # 0 と π は不安定、ω<Ω
for _s in _vals: assert _lo.subs(_s)>0>_pi.subs(_s) and _cs.subs(_s)>1                       # Ω<Ωc では 0 だけが安定
# 数値積分（a=0.01 なので、ずれは a^2 の程度と数値微分の誤差）
_Wn=float(_W3.subs({g:gn,l:ln})); _z,_xx,_yy,_ss,_ff=run(_Wn,a); _n4={g:gn,l:ln,_a:a,_m:1,W:_Wn}
_rr=np.hypot(_xx-float(_cx.subs(_n4)),_yy-float(_cy.subs(_n4)))
for _p,_e in [(_rr.min(),_R),(_rr.max(),_R),(_ss.min(),_v4),(_ss.max(),_v4),(np.abs(_ff).max(),_Fm)]: assert _ok(_p,_e.subs(_n4),1e-3)
for _p,_i in [(spd.max(),-2),(spd.min(),-1)]: assert _ok(_p,_tex[_i][1].subs({_a:a,g:gn,l:ln,W:Wn}),1e-3)

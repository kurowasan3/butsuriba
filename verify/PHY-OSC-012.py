# M40-1: bead in straight smooth tube, tube makes angle theta with vertical axis, rotates at omega.
# spring from O (on axis, lower end) natural length l, const k. r = distance along tube.
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,k,g,l,w,th,t=sp.symbols('m k g l omega theta t',positive=True)
r=sp.Function('r')(t)
# Lagrangian in inertial frame (independent of centrifugal-force reasoning)
Tk=sp.Rational(1,2)*m*(r.diff(t)**2+w**2*r**2*sp.sin(th)**2)
V=sp.Rational(1,2)*k*(r-l)**2+m*g*r*sp.cos(th)
Lg=Tk-V
eom=sp.simplify(sp.diff(Lg.diff(r.diff(t)),t)-Lg.diff(r))
print('EOM: m r\'\' =', sp.simplify(-(eom-m*r.diff(t,2))))
K=k-m*w**2*sp.sin(th)**2
r0=(k*l-m*g*sp.cos(th))/K
print('(1) r0 check', sp.simplify((-(eom-m*r.diff(t,2))).subs(r,r0)))
T0=2*sp.pi*sp.sqrt(m/k); Tw=2*sp.pi*sp.sqrt(m/K)
# (3) release at r=l (natural length) from rest rel. to tube: amplitude |r0-l|
A=sp.simplify(r0-l); print('(3) r0-l =',sp.factor(A))
rmax=sp.simplify(2*r0-l); print('    farthest r =',sp.factor(rmax))
# (4) Tw=2T0
wsol=sp.solve(sp.Eq(Tw**2,4*T0**2),w); print('(4) omega =',wsol)
ws=wsol[0]; r0s=sp.simplify(r0.subs(w,ws)); print('    r0 =',r0s,' rmax=',sp.simplify(2*r0s-l))
# numeric check of (3),(4)
sub={m:0.1,k:20.0,g:9.8,l:0.3,th:sp.pi/3}
wn=float(ws.subs(sub))
def f(tt,y): return [y[1], (-(sub[k])*(y[0]-sub[l]) + sub[m]*wn**2*y[0]*np.sin(np.pi/3)**2 - sub[m]*sub[g]*np.cos(np.pi/3))/sub[m]]
rr=solve_ivp(f,[0,3],[sub[l],0],rtol=1e-11,atol=1e-13,max_step=1e-4)
print('num rmax',rr.y[0].max(),' th',float((2*r0s-l).subs(sub)))
# period from zero crossings of velocity
v=rr.y[1]; tt=rr.t; idx=np.where((v[:-1]>0)&(v[1:]<=0))[0]
print('num period',np.diff(tt[idx])[:2],' th',float((Tw.subs(w,ws)).subs(sub)), ' T0',float(T0.subs(sub)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{m:.13,k:23.0,g:9.8,l:.34,w:7.1,th:.83}, {m:.41,k:57.0,g:9.8,l:.52,w:5.3,th:1.21}]
_q=sp.symbols('_q',positive=True)
_F=sp.expand(-(eom-m*r.diff(t,2))).subs(r,_q)                # ラグランジュ方程式の m r'' を r の式に
_r0=sp.solve(_F,_q)[0]; _K=-sp.diff(_F,_q); _T=2*sp.pi*sp.sqrt(m/_K)
_pos=lambda eq,n=w:[_z for _z in sp.solve(eq,n) if _z.subs(_vals[0])>0]
_wl,=_pos(_F.subs(_q,l)); _wc,=_pos(_K)
_far,=[_z for _z in sp.solve(sp.cancel(sp.integrate(_F,(_q,l,sp.Symbol('_y')))/(sp.Symbol('_y')-l)),sp.Symbol('_y'))]   # l から静かに出て、仕事が 0 に戻る所
_w4,=_pos(sp.Eq(m/_K,4*m/_K.subs(w,0)))
_rm=_far.subs(w,_w4)
check(__file__, [('1','r_0',_r0), ('2','ω',_wl), ('3','T',_T), ('4','ω',_w4), ('4','r の最大値',_rm)], vals=_vals)
_tex=[('1 ω の上限',_wc,sp.sqrt(k/m)/sp.sin(th)), ('3 折り返し 2r0-l',_far,2*(k*l-m*g*sp.cos(th))/(k-m*w**2*sp.sin(th)**2)-l),
      ('3 折り返し',_far,(k*l-2*m*g*sp.cos(th)+m*w**2*l*sp.sin(th)**2)/(k-m*w**2*sp.sin(th)**2))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    assert (k*l-2*m*g*sp.cos(th)).subs(_s)>0 and (_wc-w).subs(_s)>0 and _K.subs(w,.99*_wc).subs(_s)>0>_K.subs(w,1.01*_wc).subs(_s)
    assert (_rm-l).subs(_s)>0 and _far.subs(_s)>0            # (4) では l が最小、_rm が最大
assert _ok(rr.y[0].max(),_rm.subs(sub)) and _ok(rr.y[0].min(),sub[l]) and _ok(np.diff(tt[idx])[0],_T.subs(w,_w4).subs(sub),3e-4)     # 数値積分（周期は刻み 1e-4 の分だけずれる）

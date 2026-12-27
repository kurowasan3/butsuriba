# M32-1 verification: A (frictionless, on spring) pushes B (kinetic friction mu) ; separation point shifted by friction
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp

m, M, k, mu, g, d, x = sp.symbols('m M k mu g d x', positive=True)
a = (-k*x - mu*M*g)/(m+M)                 # common acceleration (moving right, +x)
N = sp.simplify(M*a + mu*M*g)            # B: M a = N - mu M g
print('(1) N =', sp.factor(N))
x1 = sp.solve(sp.Eq(N, 0), x)[0]
print('(2) x1 =', x1)
c = -mu*M*g/k; R = d - mu*M*g/k
print('    turning point together =', sp.simplify(c+R), ' need > x1 -> d >', sp.simplify(x1 + mu*M*g/k + mu*M*g/k))
v1sq = sp.simplify(k/(m+M)*(R**2 - (x1-c)**2))
print('(3) v1^2 =', sp.factor(v1sq))
# energy-method cross-check: (1/2)k d^2 - (1/2)k x1^2 - mu M g (d+x1) = (1/2)(m+M)v1^2
print('    energy check:', sp.simplify(sp.Rational(1,2)*k*d**2 - sp.Rational(1,2)*k*x1**2 - mu*M*g*(d+x1) - sp.Rational(1,2)*(m+M)*v1sq))
cos_t = sp.simplify(-(x1-c)/R)
print('    cos(omega t1) =', cos_t)
xB = x1 + v1sq/(2*mu*g)
xAmax = sp.sqrt(x1**2 + m*v1sq/k)
print('(4) xB_stop =', sp.simplify(xB))

# ---------- numerical ----------
def sim(mv, Mv, kv, muv, gv, dv):
    def together(t, y): return [y[1], (-kv*y[0] - muv*Mv*gv)/(mv+Mv)]
    def ev(t, y): return mv*(-kv*y[0]) / mv * 0 + (muv*mv*gv - kv*y[0])   # N*(m+M)/M
    ev.terminal = True; ev.direction = -1
    s = solve_ivp(together, [0, 100], [-dv, 0], events=ev, rtol=1e-11, atol=1e-13, max_step=1e-3)
    t1 = s.t_events[0][0]; xs, vs = s.y_events[0][0]
    # after separation
    tB = vs/(muv*gv)
    ts = np.linspace(0, 6*np.pi*np.sqrt(mv/kv) + tB, 200001)
    w = np.sqrt(kv/mv)
    xA = xs*np.cos(w*ts) + vs/w*np.sin(w*ts)
    xBt = np.where(ts < tB, xs + vs*ts - 0.5*muv*gv*ts**2, xs + vs**2/(2*muv*gv))
    gap = xBt - xA
    return t1, xs, vs, xA.max(), xBt[-1], gap[1:].min()

for vals in [(1.0, 2.0, 50.0, 0.3, 9.8, 0.5), (2.0, 1.0, 80.0, 0.2, 9.8, 0.3), (1.0, 1.0, 20.0, 0.1, 9.8, 0.4)]:
    mv, Mv, kv, muv, gv, dv = vals
    sub = {m: mv, M: Mv, k: kv, mu: muv, g: gv, d: dv}
    t1, xs, vs, xAm, xBs, gapmin = sim(*vals)
    t1f = float(sp.sqrt((m+M)/k).subs(sub)*(np.pi - np.arccos(float(-cos_t.subs(sub)))))
    print(vals, f'| x1 {xs:.6f}/{float(x1.subs(sub)):.6f} v1 {vs:.6f}/{float(sp.sqrt(v1sq).subs(sub)):.6f}'
          f' t1 {t1:.6f}/{t1f:.6f} xB {xBs:.6f}/{float(xB.subs(sub)):.6f} xAmax {xAm:.6f}/{float(xAmax.subs(sub)):.6f} min gap {gapmin:.3e}')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{m:1.3,M:2.1,k:47.0,mu:.31,g:9.8,d:.63,x:-.17}, {m:2.2,M:.9,k:83.0,mu:.23,g:9.8,d:.29,x:.021}]
# 一体の運動方程式 a(x) から：中心 a=0、ω^2=-da/dx、-d から静かに出発する単振動 x=c-R cosωt
_y=sp.symbols('_y',real=True); _w=sp.sqrt(-sp.diff(a,x)); _c0=sp.solve(a.subs(x,_y),_y)[0]; _R=d+_c0
_t1=sp.acos(-(x1-_c0)/_R)/_w
_v2=2*sp.integrate(a,(x,-d,x1))                              # v^2/2 = ∫a dx
check(__file__, [('1','N',N), ('2','x_1',x1), ('3','v_1',sp.sqrt(_v2)), ('3','t_1',_t1)], vals=_vals)
_dmin=sp.solve(sp.Eq(_c0+_R,x1),d)[0]                        # 一体のままの右端がちょうど x1
_xB=x1+_v2/(2*mu*g)
_tex=[('2 d の下限',_dmin,mu*(m+2*M)*g/k), ('4 x_B',_xB,(k**2*d**2-2*mu*M*g*k*d+mu**2*m**2*g**2)/(2*mu*g*k*(m+M)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    assert (d-_dmin).subs(_s)>0 and _v2.subs(d,1.01*_dmin).subs(_s)>0
    _r=sim(*[_s[_q] for _q in (m,M,k,mu,g,d)])               # 数値積分：t1, x1, v1, A の最大の x, B の止まる x, 間隔の最小
    for _have,_want in zip(_r,(_t1,x1,sp.sqrt(_v2),xAmax,_xB)): assert _ok(_have,_want.subs(_s))
    assert _r[5]>0 and _r[3]<_r[4]                           # 再び接触しない（A の右端は B の止まる位置より左）

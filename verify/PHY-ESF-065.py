# 円錐面内の荷電小球：3次元の運動方程式を数値積分して振動数を測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
k, Q, q, m, g, al, s, s0 = sp.symbols('k Q q m g alpha s s_0', positive=True)
# 解析（独立に：ラグランジアン的な実効ポテンシャルを sympy で）
L = sp.symbols('L', positive=True)
V = L**2/(2*m*s**2*sp.sin(al)**2) + m*g*s*sp.cos(al) + k*Q*q/s
s0e = sp.sqrt(k*Q*q/(m*g*sp.cos(al)))
T0 = 2*sp.pi/sp.sqrt(sp.diff(V.subs(L, 0), s, 2).subs(s, s0e)/m)
Lc = sp.solve(sp.diff(V, s), L)[0]           # 円運動の角運動量
w2 = sp.simplify((sp.diff(V, s, 2)/m).subs(L, Lc))
w = sp.sqrt(w2).subs(k*Q*q, m*g*sp.cos(al)*s0**2)
w = sp.simplify(w.subs(Q, m*g*sp.cos(al)*s0**2/(k*q)))
v1 = sp.sqrt((s/m)*(m*g*sp.cos(al) - k*Q*q/s**2)).subs(Q, m*g*sp.cos(al)*s0**2/(k*q)).subs(s, 2*s0)
# 数値：円錐面上の運動（ρ, z=ρ cotα 拘束）を直交座標で数値積分（拘束は円錐座標 s, φ で）
gv, alv, s0v, mv = 9.8, 0.6, 1.0, 1.0
kQq = mv*gv*np.cos(alv)*s0v**2
def run(sc, eps):
    vphi = np.sqrt(sc*(gv*np.cos(alv) - kQq/(mv*sc**2)))
    Lz = mv*sc*np.sin(alv)*vphi
    def rhs(t, y):
        ss, sd = y
        acc = Lz**2/(mv**2*ss**3*np.sin(alv)**2) - gv*np.cos(alv) + kQq/(mv*ss**2)
        return [sd, acc]
    sol = solve_ivp(rhs, [0, 20], [sc*(1+eps), 0], max_step=1e-3, rtol=1e-10, atol=1e-12)
    x = sol.y[0] - sc; zc = np.where(np.diff(np.sign(x)) != 0)[0]
    return np.pi/np.mean(np.diff(sol.t[zc]))
for sc in [2.0, 1.3, 5.0]:
    wn = run(sc, 1e-4)
    we = float(w.subs({g: gv, al: alv, s0: s0v, s: sc}))
    print(sc, wn, we); assert abs(wn/we - 1) < 1e-3
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{k: 1.3, Q: 0.7, q: 0.9, m: 1.7, g: 9.8, al: 0.5, s: 2.2, s0: 1.1}, {k: 0.6, Q: 1.4, q: 2.1, m: 0.5, g: 3.0, al: 1.1, s: 0.9, s0: 0.4}]
check(__file__, [('1', 's_0', s0e), ('2', 'T_0', T0.subs(Q, m*g*sp.cos(al)*s0**2/(k*q))), ('3', 'v_1', v1), ('4', 'ω', w),
                 ('5', 's→s_0の極限', sp.limit(w, s, s0))], vals=Vs)

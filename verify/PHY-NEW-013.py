# PHY-NEW-013 検算：加速して上昇するエレベーターの中で手放した小球
# 地上の座標で小球の運動を数値積分し，床との付着は「硬いばね＋臨界減衰のダンパー」の接触でモデル化して，
# ダンパーで失われるエネルギー（熱）を直接積分する．箱の運動は加速度 a に固定（ケーブルが必要な力を与える）．
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
M, m, g, a, h, u = sp.symbols('M m g a h u', positive=True)

def simulate(Mv, mv, gv, av, hv, uv, K=4e6):
    C = 2*np.sqrt(K*mv)
    floor = lambda t: uv*t + av*t*t/2            # 箱の床の位置（手を放した時刻 0，床の初期位置 0）
    floorv = lambda t: uv + av*t
    def rhs(t, y, stuck=False):
        x, v, Qd, Iv = y
        d = floor(t) - x; dd = floorv(t) - v       # 床へのめり込み
        F = K*d + C*dd if (stuck or d > 0) else 0.0  # 付着した後は引く向きの力も出せる
        return [v, -gv + F/mv, (C*dd*dd if (stuck or d > 0) else 0.0), F]
    hit = lambda t, y: floor(t) - y[0]; hit.terminal = True; hit.direction = 1
    s1 = solve_ivp(rhs, [0, 10], [hv, uv, 0, 0], events=hit, rtol=1e-11, atol=1e-13, max_step=1e-3)
    t1 = s1.t_events[0][0]; y1 = s1.y_events[0][0]
    vs = s1.y[1]; top = bool(np.any(vs[:-1] > 0) and np.any(vs < 0)) if uv > 0 else False
    T = 40*np.sqrt(mv/K)
    s2 = solve_ivp(lambda t, y: rhs(t, y, True), [t1, t1 + T], y1, rtol=1e-10, atol=1e-14, max_step=T/4000)
    Q = s2.y[2, -1]
    # ケーブルの力積：床が小球を押す力の力積から，その間の重力分（付着後の静的な支え）を除く
    I = s2.y[3, -1] - mv*(gv + av)*T
    return dict(t1=t1, v1=y1[1], Q=Q, I=I, top=top)
r = simulate(5.0, 0.3, 9.8, 2.0, 1.2, 0.7)
print(r)
# Q が u によらない
qs = [simulate(5.0, 0.3, 9.8, 2.0, 1.2, uv)['Q'] for uv in (0.0, 0.7, 3.0, 12.0)]
assert max(qs) - min(qs) < 1e-4*max(qs)
# 最高点がある条件の境界 g√(2h/(g+a)) の前後
ub = 9.8*np.sqrt(2*1.2/11.8)
assert simulate(5.0, 0.3, 9.8, 2.0, 1.2, ub*0.98)['top'] and not simulate(5.0, 0.3, 9.8, 2.0, 1.2, ub*1.02)['top']

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cache = {}
def S(key):
    def f(d):
        k = tuple(float(d[s]) for s in (M, m, g, a, h, u))
        if k not in cache: cache[k] = simulate(*k)
        return cache[k][key]
    return f
_v = [{M: 5.0, m: 0.3, g: 9.8, a: 2.0, h: 1.2, u: 0.7}, {M: 2.2, m: 1.1, g: 9.8, a: 0.6, h: 0.5, u: 4.0}]
# 張力・相対加速度は運動方程式から（箱と小球をそれぞれ質点とみる）
Tt = sp.symbols('T')
T0 = sp.solve(sp.Eq(Tt - (M+m)*g, (M+m)*a), Tt)[0]; T1 = sp.solve(sp.Eq(Tt - M*g, M*a), Tt)[0]
check(__file__, [('1', 'T_0', T0), ('1', 'T_1', T1), ('2', 'α', a - (-g)), ('2', 't_1', S('t1')),
                 ('3', 'v_1', S('v1')), ('4', 'I', S('I')), ('4', 'Q', S('Q'))], vals=_v, tol=2e-3)

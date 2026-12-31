# PHY-OPT-097：層の中を光線で追って B・C の間隔を求め，見かけの深さ（近軸の2本の光線の交点）と連立して n, t を解く
import numpy as np, sympy as sp
from scipy.optimize import fsolve
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def spacing(theta, n, t, ng, tg):
    """B と C の出射点の水平距離から，光に垂直な間隔を求める（層を1つずつ屈折させて進む）"""
    def go(x, z, ang_air, layers):     # 下向きに layers を通る（z は下向き正）
        for (nn, th) in layers:
            a = np.arcsin(np.sin(ang_air) / nn); x += th * np.tan(a); z += th
        return x
    xg = go(0.0, 0, theta, [(ng, tg)])                 # ガラスと液体の境界 P1
    xB = go(xg, 0, theta, [(ng, tg)])                  # B は P1 で反射して上面へ
    xC = go(go(go(xg, 0, theta, [(n, t)]), 0, theta, [(n, t)]), 0, theta, [(ng, tg)])
    return abs(xC - xB) * np.cos(theta)
def apparent(n, t, ng, tg):
    # 鏡の傷から出る小さい角 g の光線を空気中までたどり，逆にのばして光軸と交わる深さ
    g = 1e-5; x = t * np.tan(g); s_air = n * np.sin(g)          # 液体→ガラス→空気：sin は n sin g に保たれる
    x += tg * np.tan(np.arcsin(s_air / ng)); return x / np.tan(np.arcsin(s_air))
th, ns, ts, ngs, tgs = sp.symbols('θ n t n_g t_g', positive=True)
fs = lambda v: spacing(*(float(v[k]) for k in (th, ns, ts, ngs, tgs)))
fD = lambda v: apparent(*(float(v[k]) for k in (ns, ts, ngs, tgs)))
vals = [{th: 0.7, ns: 1.37, ts: 0.8, ngs: 1.52, tgs: 0.2}, {th: 1.1, ns: 1.45, ts: 1.6, ngs: 1.7, tgs: 0.5}]
# (4) 小さい角での比 s/(t/n) と 2θ を比べる
lim = lambda v: spacing(float(v[th]) * 1e-4, float(v[ns]), float(v[ts]), 1.5, 0.3) / (float(v[ts]) / float(v[ns])) / 1e-4
check(__file__, [('1', 'D', fD), ('2', 's', fs), ('4', '比', lim)], vals=vals, tol=1e-6, skip={('3', 'n'): '下で照合', ('3', 't'): '下で照合'})
theta = np.arcsin(0.80)
sol = fsolve(lambda v: [apparent(v[0], v[1], 1.50, 0.30) - 0.875, spacing(theta, v[0], v[1], 1.50, 0.30) - 0.81], [1.5, 1.0], xtol=1e-13)
check(__file__, [('3', 'n', sol[0]), ('3', 't', sol[1])], vals={}, tol=1e-6,
      skip={('1', 'D'): '上で照合', ('2', 's'): '上で照合', ('4', '比'): '上で照合'})

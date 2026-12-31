# PHY-OPT-096：凸レンズ＋平面鏡（光線を (高さ, 傾き) で追い，鏡では向きを折り返す。鏡の傾きは傾きに 2ε を加える）
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def final_image(a, d, f, eps=0.0, h=1e-3):
    """物体の先端（高さ h）から出た2本の光線を往復させ，戻ってきた光線の交点 → (x, 高さ)"""
    rays = []
    for s0 in (0.0, -h / a * 0.7):
        y, s = h, s0                       # 進む向きを正とした座標での高さと傾き
        y += s * a; s -= y / f             # 物体→L
        y += s * d                         # L→M
        s = s + 2 * eps                    # 反射：戻る向きを正にとり直すと，傾き dy/dz' はそのまま（高さもそのまま）
        y += s * d; s -= y / f             # M→L（戻り）
        rays.append((y, s))
    (y1, s1), (y2, s2) = rays
    x = -(y1 - y2) / (s1 - s2)             # L の前方へ x 進んだ所で交わる
    return x, y1 + s1 * x
a, d, f, eps = sp.symbols('a d f ε', positive=True)
fx = lambda v: final_image(float(v[a]), float(v[d]), float(v[f]))[0]
fm = lambda v: final_image(float(v[a]), float(v[d]), float(v[f]))[1] / 1e-3
def fd(v):
    from scipy.optimize import brentq
    A, F = float(v[a]), float(v[f])
    return brentq(lambda dd: 1e-3 / final_image(A, dd, F)[1] - 1, F * 1.0001, F * 50 + 10 * A * F / (A - F))
vals = [{a: 2.7, d: 1.9, f: 1.1, eps: 1e-3}, {a: 5.3, d: 0.6, f: 1.6, eps: 2e-3}]
# (1) d=0：平行光（a→∞）が戻って集まる位置
x_inf = final_image(1e9, 1e-12, 1.0, h=1e3)[0]
# (4) d=f
fm4 = lambda v: final_image(float(v[a]), float(v[f]), float(v[f]))[1] / 1e-3
fx4 = lambda v: final_image(float(v[a]), float(v[f]), float(v[f]))[0]
# (5) ずれ：d=f, a=f で鏡を傾けたときの像の高さの変化（a=f では像は無限遠でなく x=f にできる）
def shift(v):
    F, E = float(v[f]), float(v[eps])
    return abs(final_image(F, F, F, E)[1] - final_image(F, F, F, 0)[1])
# (3) の配置では傾けても像は動かない
for v in vals:
    A, F = float(v[a]), float(v[f]); D = A * F / (A - F)
    assert abs(final_image(A, D, F, 1e-3)[1] - final_image(A, D, F, 0)[1]) < 1e-9
    assert abs(final_image(A, D, F)[0] - A) < 1e-9
check(__file__, [('1', '焦点距離', lambda v: x_inf * float(v[f])), ('2', 'x', fx), ('2', 'm', fm), ('3', 'd', fd), ('4', 'm', fm4), ('4', 'x', fx4), ('5', 'ずれ', shift)],
      vals=vals, tol=1e-6, skip={('3', '値'): '下で照合'})
check(__file__, [('3', '値', fd({a: 15.0, f: 10.0}))], vals={}, tol=1e-6,
      skip={k: '上で照合' for k in [('1', '焦点距離'), ('2', 'x'), ('2', 'm'), ('3', 'd'), ('4', 'm'), ('4', 'x'), ('5', 'ずれ')]})

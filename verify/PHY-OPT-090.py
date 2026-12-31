# PHY-OPT-090：動くくさびとヤングの実験（正確な距離で光路差 0 の点を数値で探し，定点の強度の時間変化から周期を測る）
import numpy as np, sympy as sp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
L, n, d, w0, al, u, t, lam = sp.symbols('L n d w_0 α u t λ', positive=True)
def y0num(s):
    Lv, nv, dv, wv = (float(s[k]) for k in (L, n, d, w0)); w = wv + float(s[al]) * float(s[u]) * float(s[t])
    f = lambda y: (np.hypot(Lv, y + dv / 2) - np.hypot(Lv, y - dv / 2)) - (nv - 1) * w   # S1 は y=+d/2
    return brentq(f, -Lv / 10, Lv / 10)
def Vnum(s):
    h = 1e-4; s2 = dict(s); s2[t] = float(s[t]) + h; return (y0num(s2) - y0num(s)) / h
def Tnum(s):
    # 定点 y=0.37 での強度の時間変化：明るさが最大になる時刻の間隔
    Lv, nv, dv, wv, av, uv, lv = (float(s[k]) for k in (L, n, d, w0, al, u, lam)); y = 0.37 * Lv * lv / dv
    ts = np.linspace(0, 5 * lv / ((nv - 1) * av * uv), 200001)
    D = (np.hypot(Lv, y + dv / 2) - np.hypot(Lv, y - dv / 2)) - (nv - 1) * (wv + av * uv * ts)
    I = np.cos(np.pi * D / lv) ** 2
    pk = ts[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]
    return np.mean(np.diff(pk))
vals = [{L: 1.3, n: 1.47, d: 4e-4, w0: 2e-5, al: 2e-3, u: 3e-3, t: 0.7, lam: 5.5e-7},
        {L: 0.8, n: 1.62, d: 7e-4, w0: 1e-5, al: 4e-3, u: 1e-3, t: 1.9, lam: 6.3e-7}]
dnu = lambda s: 1 / Tnum(s)
check(__file__, [('1', 'y_0', y0num), ('1', 'V', Vnum), ('2', 'T', Tnum), ('4', 'Δν', dnu)], vals=vals, tol=2e-3,
      skip={k: '下で照合' for k in [('3', 'α'), ('3', '本数'), ('4', '値'), ('5', '周期')]})
# (3)(4)(5) 数値
s3 = {L: 1.0, n: 1.5, d: 5e-4, w0: 0, u: 2.0e-3, t: 0, lam: 600e-9}
alpha = brentq(lambda a: Tnum({**s3, al: a}) - 0.20, 1e-4, 1e-2)
N = (1.5 - 1) * alpha * 1.0e-2 / 600e-9
# 位相の時間変化から振動数のずれ（S1 の光の位相 φ = 2π(ν t - (n-1)w/λ)）
nu_shift = -((1.5 - 1) * alpha * 2.0e-3 / 600e-9)
# (5) 逆向き：光路差の変化率が2倍
T_opp = 600e-9 / (2 * (1.5 - 1) * alpha * 2.0e-3)
check(__file__, [('3', 'α', alpha), ('3', '本数', N), ('4', '値', -nu_shift), ('5', '周期', T_opp)], vals={}, tol=2e-3,
      skip={('1', 'y_0'): '上で照合', ('1', 'V'): '上で照合', ('2', 'T'): '上で照合', ('4', 'Δν'): '上で照合'})

# PHY-OPT-089：色消しレンズ（色ごとの屈折率で光線行列を組み，合成の焦点距離が色によらない条件を数値で探す）
import numpy as np, sympy as sp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
glass = {'crown': (1.50, 0.0080), 'flint': (1.60, 0.016)}
def n_of(g, c):   # c = -1/2 (C 線), 0 (d 線), +1/2 (F 線)
    nd, dn = glass[g]; return nd + c * dn
def efl(lenses, gaps=()):
    """lenses: [(屈折力)], gaps: 間隔 → 合成の焦点距離（光線行列）"""
    M = np.eye(2)
    for i, P in enumerate(lenses):
        M = np.array([[1, 0], [-P, 1]]) @ M
        if i < len(gaps): M = np.array([[1, gaps[i]], [0, 1]]) @ M
    return -1 / M[1, 0]
# (1) クラウン単レンズ f=50 cm
K = 1 / (0.50 * 50)
fC = efl([(n_of('crown', -.5) - 1) * K]); fF = efl([(n_of('crown', .5) - 1) * K])
# (2) K1, K2 を色消しと合成 50 cm の2条件から数値で解く
def resid(v):
    K1, K2 = v
    F = lambda c: efl([(n_of('crown', c) - 1) * K1, (n_of('flint', c) - 1) * K2])
    return [1 / F(0) - 1 / 50, 1 / F(.5) - 1 / F(-.5)]
from scipy.optimize import fsolve
K1, K2 = fsolve(resid, [0.1, -0.05], xtol=1e-14)
f1 = 1 / ((1.50 - 1) * K1); f2 = 1 / ((1.60 - 1) * K2)
# (3) 両凸 R1=R, R2=-R ; フリントは R1'=-R, R2'
R = 2 / K1
inv_R2p = 1 / (-R) - K2
assert abs(inv_R2p) < 1e-12        # 平面
# (4) 同じガラス（n=1.5），f_a, f_b を離して置く：dF/dn=0 となる d を数値で探す
fa_s, fb_s = sp.symbols('f_a f_b', positive=True)
def d_achro(s):
    fa, fb = float(s[fa_s]), float(s[fb_s]); n0 = 1.5
    Ka, Kb = 1 / ((n0 - 1) * fa), 1 / ((n0 - 1) * fb)
    dFdn = lambda d: (efl([(n0 + 1e-6 - 1) * Ka, (n0 + 1e-6 - 1) * Kb], [d]) - efl([(n0 - 1e-6 - 1) * Ka, (n0 - 1e-6 - 1) * Kb], [d])) / 2e-6
    return brentq(dFdn, 1e-6, min(fa, fb) * 0.999 + max(fa, fb) * 0.999)
# 接して重ねた同じガラス：色による変化 ∝ 1/F（0 にならない）
Ka, Kb = 1 / (0.5 * 3.0), -1 / (0.5 * 5.0)
d1 = efl([(1.504 - 1) * Ka, (1.504 - 1) * Kb]) - efl([(1.496 - 1) * Ka, (1.496 - 1) * Kb]); assert abs(d1) > 1e-3
check(__file__, [('4', 'd', d_achro)], vals=[{fa_s: 3.0, fb_s: 1.0}, {fa_s: 2.3, fb_s: 4.1}], tol=1e-5,
      skip={k: '下で照合' for k in [('1', 'f_C-f_F'), ('2', 'f_1'), ('2', 'f_2'), ('3', 'R'), ('4', '値')]})
check(__file__, [('1', 'f_C-f_F', fC - fF), ('2', 'f_1', f1), ('2', 'f_2', f2), ('3', 'R', R), ('4', '値', d_achro({fa_s: 3.0, fb_s: 1.0}))],
      vals={}, tol=2e-3, skip={('4', 'd'): '上で照合'})

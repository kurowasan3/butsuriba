# PHY-OPT-063 溝形の鏡：放物線の各点で法線を使って光線を反射させ（ベクトルの反射の式），管の中心との距離を数値で調べる
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import brentq
from anscheck import check

def reflect(x, f, tilt=0.0):
    # 鏡上の点 (x, x^2/4f) に，-y 向きから tilt だけ傾いた光が入る．反射光の点と向きを返す
    P = np.array([x, x * x / (4 * f)])
    nrm = np.array([-x / (2 * f), 1.0]); nrm /= np.linalg.norm(nrm)
    d = np.array([np.sin(tilt), -np.cos(tilt)])
    r = d - 2 * np.dot(d, nrm) * nrm
    return P, r
def dist(Q, P, r):
    w = Q - P
    return abs(w[0] * r[1] - w[1] * r[0])
def x_of_psi(psi, f):
    # F から頂点向きと角 psi をなす直線と放物線の交点（x>0）
    return brentq(lambda x: np.arctan2(x, f - x * x / (4 * f)) - psi, 1e-9, 1e3)
def rho(s):
    x = x_of_psi(s['ψ'], s['f']); return np.hypot(x, x * x / (4 * s['f']) - s['f'])
def miss(x, f, dl):
    P, r = reflect(x, f, dl)
    return dist(np.array([0.0, f]), P, r)
def amin(s):
    x = x_of_psi(s['ψ_r'], s['f'])
    return max(miss(x, s['f'], s['δ']), miss(x, s['f'], -s['δ']), miss(-x, s['f'], s['δ']))
def pmin(s):
    x = x_of_psi(s['ψ'], s['f'])
    return miss(x, s['f'], s['δ']) / 1.0
def C(s):
    x = x_of_psi(s['ψ_r'], s['f'])
    return 2 * x / (2 * np.pi * amin(s))
sets = [{'f': 0.5, 'ψ': 1.1, 'ψ_r': 1.3, 'δ': 4.7e-3, 'ρ': 0.0}, {'f': 1.3, 'ψ': 0.6, 'ψ_r': 2.0, 'δ': 1e-3, 'ρ': 0.0}]
for s in sets: s['ρ'] = rho(s)
# (3) C を最大にする ψ_r
psis = np.linspace(0.3, 2.6, 2301)
Cs = [C({'f': 0.5, 'ψ_r': p, 'δ': 4.7e-3}) for p in psis]
pbest = psis[int(np.argmax(Cs))]; Cbest = max(Cs)
xr = x_of_psi(pbest, 0.5)
# (4) 管をずらしたときの当たる割合（入射位置 x を一様にとる）
f, a, sft = 0.5, 4.0e-3, 5.0e-3
xs = np.linspace(-2 * f, 2 * f, 200001)
def frac(Q):
    hit = [dist(Q, *reflect(x, f)) <= a for x in xs]
    return np.mean(hit)
fa = frac(np.array([0.0, f - sft])); fb = frac(np.array([sft, f]))
print('ψ_r 最良', np.degrees(pbest), 'C', Cbest, 'W', 2 * xr, '割合', fa, fb)
check(__file__, [('1', 'ρ', rho), ('2', '最小値', pmin), ('2', 'a_min', amin), ('3', 'C', C)], vals=sets, tol=2e-3,
      skip={('3', 'ψ_r'): '下で照合', ('3', '最大値'): '下で照合', ('3', 'W'): '下で照合', ('3', 'a_min'): '下で照合', ('4', '頂点の向き'): '下で照合', ('4', 'x の向き'): '下で照合'})
check(__file__, [('3', 'ψ_r', np.degrees(pbest)), ('3', '最大値', Cbest), ('3', 'W', 2 * xr), ('3', 'a_min', amin({'f': 0.5, 'ψ_r': np.pi / 2, 'δ': 4.7e-3}) * 1000),
                 ('4', '頂点の向き', fa), ('4', 'x の向き', fb)], vals={}, tol=6e-3,
      skip={('1', 'ρ'): '上で照合', ('2', '最小値'): '上で照合', ('2', 'a_min'): '上で照合', ('3', 'C'): '上で照合'})

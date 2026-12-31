# PHY-OPT-070：光ファイバージャイロ（追いかけの方程式を数値で解き，Ω→0 の傾きと比べる）
import numpy as np
from scipy.optimize import brentq


def arrive(Lpath, u, v):
    """静止系で速さ u の光が，速さ v で逃げる（v<0 なら近づく）終点を，道のり Lpath だけ先から追う：u t = Lpath + v t を数値で解く"""
    return brentq(lambda t: u * t - Lpath - v * t, 0, 1e6 * Lpath / u)


def times(R, W, c, N=1, n=1.0, model='fresnel'):
    v = R * W; Lp = 2 * np.pi * R * N
    if model == 'fresnel':
        up, um = c / n + v * (1 - 1 / n ** 2), c / n - v * (1 - 1 / n ** 2)
    elif model == 'a':
        up, um = c / n, c / n
    else:
        up, um = c / n + v, c / n - v
    return arrive(Lp, up, v), arrive(Lp, um, -v)


def dt_lin(R, W, c, **k):
    h = 1e-7 * c / R                                # 小さい Ω で 1 次の傾き
    tp, tm = times(R, h, c, **k)
    return (tp - tm) / h * W


import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
V = [{'R': 1.3, 'Ω': 0.7, 'c': 50.0, 'N': 3.0, 'n': 1.45, 'ℓ': 2 * np.pi * 1.3 * 3.0, 'l': 2 * np.pi * 1.3 * 3.0, 'λ': 0.4, 'Δt': 0.37},
     {'R': 0.6, 'Ω': 1.9, 'c': 80.0, 'N': 7.0, 'n': 1.8, 'ℓ': 2 * np.pi * 0.6 * 7.0, 'l': 2 * np.pi * 0.6 * 7.0, 'λ': 1.3, 'Δt': 2.1}]
# (3) 数値
lam, c, ell, R, dphi = 1.5e-6, 3.0e8, 1.2e3, 5.0e-2, 1.0e-6
N = ell / (2 * np.pi * R)
slope = dt_lin(R, 1.0, c, N=N, n=1.45) * 2 * np.pi * c / lam   # Δφ / Ω
Wmin = dphi / slope
print('Wmin', Wmin, 'n による違い', dt_lin(R, 1.0, c, N=N, n=1.45) / dt_lin(R, 1.0, c, N=N, n=1.0))
# (5) 同じ長さで R を2倍
r5 = (dt_lin(2 * R, 1.0, c, N=N / 2, n=1.45)) / dt_lin(R, 1.0, c, N=N, n=1.45)
sig = lambda z, k: float(f'{z:.{k-1}e}')
check(__file__, [('1', '時計回り', lambda s: times(s['R'], s['Ω'], s['c'])[0]),
                 ('1', '反時計回り', lambda s: times(s['R'], s['Ω'], s['c'])[1]),
                 ('1', 'Δt', lambda s: dt_lin(s['R'], s['Ω'], s['c'])),
                 ('2', 'Δt', lambda s: dt_lin(s['R'], s['Ω'], s['c'], N=s['N'], n=s['n'])),
                 ('3', 'Δφ', lambda s: dt_lin(s['R'], s['Ω'], s['c'], N=s['N'], n=s['n']) * 2 * np.pi * s['c'] / s['λ']),   # ℓ=2πRN の組で
                 ('3', 'Ω', sig(Wmin, 2)),
                 ('4', 'a', lambda s: dt_lin(1.0, 0.3, 40.0, N=2, n=s['n'], model='a') / dt_lin(1.0, 0.3, 40.0, N=2, n=s['n'])),
                 ('4', 'b', lambda s: dt_lin(1.0, 0.3, 40.0, N=2, n=s['n'], model='b') / dt_lin(1.0, 0.3, 40.0, N=2, n=s['n'])),
                 ('5', '倍率', round(r5, 4))], vals=V, tol=1e-4)

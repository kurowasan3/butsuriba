# 気体放電：1次元の生成・再結合・移動のモデル（正負イオンの連続の式）を数値的に定常まで解き，電流–電圧特性を作って答えと照合する
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

e = 1.6e-19; A = 1.0e-2; d = 1.0e-2
Is = 1.6e-7; Ut, t0 = 1.0e2, 1.0e-4; U, I = 5.0e-3, 8.0e-10
Z = Is/(e*A*d); mu = d**2/(Ut*t0)

def current(Zv, rv, muv, Uv, N=200, steps=None):
    """正イオンは +x へ，負イオンは -x へ速さ μU/d。上流差分で定常まで時間発展し，電流を返す（空間電荷の電場は無視）"""
    w = muv*Uv/d; dx = d/N
    n0 = np.sqrt(Zv/rv); tr = 1/(rv*n0)
    dt = min(0.4*dx/w, 0.2*tr)
    p = np.full(N, n0); m = np.full(N, n0)
    T = 10*min(d/w, tr)
    for _ in range(int(T/dt)):
        rec = rv*p*m
        fp = w*p; fm = w*m
        dp = Zv - rec - (fp - np.concatenate(([0.0], fp[:-1])))/dx
        dm = Zv - rec - (fm - np.concatenate((fm[1:], [0.0])))/dx
        p += dt*dp; m += dt*dm
    return e*A*w*(p.mean() + m.mean())   # 電流 = e A w (平均の数密度の和)（変位電流は定常で 0）

# (c) の電流を再現する r を探す（n0 を経由しない）
from scipy.optimize import brentq
rfit = brentq(lambda rv: current(Z, rv, mu, U, N=40) - I, 1e-13, 1e-10, xtol=1e-18, rtol=1e-6)
n0 = np.sqrt(Z/rfit)
print('r =', rfit, 'n0 =', n0)
Isat = current(Z, rfit, mu, 1.0e4, N=200); print('飽和', Isat)
assert abs(Isat - Is)/Is < 2e-2
I4 = current(4*Z, rfit, mu, U, N=40)
G = I/U; Uc = Is/G; tc = d**2/(mu*Uc)
ratio = tc*rfit*n0
Zs, rs, Iss, es, As, ds = sp.symbols('Z r I_s e A d', positive=True)
check(__file__, [('1', 'n_0', sp.sqrt(Zs/rs)), ('2', 'Z', Iss/(es*As*ds)), ('3', 'μ', mu), ('3', 'n_0', n0), ('3', 'r', rfit),
                 ('4', '電流', I4), ('5', 'U_c', Uc), ('5', 't_c', tc), ('5', 't_c/τ_r', ratio)],
      vals=[{Zs: 1.3, rs: 0.7, Iss: 2.1, es: 0.5, As: 1.9, ds: 0.8}, {Zs: 0.4, rs: 1.6, Iss: 0.9, es: 1.2, As: 0.6, ds: 1.5}], tol=1.5e-2)

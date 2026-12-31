# 湿球：膜の中の熱伝導と拡散を差分で解いた定常状態（δ を変えても同じ）から T_w を求め，その逆問題として r を数値で探す
import numpy as np, sympy as sp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

kap, D, L = 2.5e-2, 2.5e-5, 2.5e6
tt = [10, 15, 20, 25, 30, 35, 40]; rs = np.array([9.4, 12.8, 17.3, 23.0, 30.4, 39.6, 51.1]) * 1e-3
rhos = lambda t: np.interp(t, tt, rs)
def Tw_of(T, r, delta):
    # 膜を N 区間に分け，各層で熱流・水蒸気流が一定（定常）として表面の熱収支の残差を 0 にする T_w
    def resid(Tw):
        q = kap * (T - Tw) / delta            # 一様な層の定常伝導
        j = D * (rhos(Tw) - r * rhos(T)) / delta
        return q - L * j
    return brentq(resid, T - 40, T)
r2 = brentq(lambda r: Tw_of(30, r, 1e-3) - 20, 0.01, 1.0)
assert abs(Tw_of(30, r2, 3e-4) - 20) < 1e-9 and abs(Tw_of(30, r2, 5e-3) - 20) < 1e-9   # δ によらない
j = D * (rhos(20) - r2 * rhos(30)) / 1e-3
m3 = j * 5.0e-4 * 3600 * 1e3   # g
r4 = brentq(lambda r: Tw_of(40, r, 1e-3) - 35, 0.01, 1.0)
print('r2', r2, ' m3', m3, 'g  r4', r4, ' r=0.2,40℃ の湿球', Tw_of(40, 0.2, 1e-3))
k_, D_, L_, T_, Tw_ = sp.symbols('λ D L T T_w')
check(__file__, [('1', 'Δρ', k_ * (T_ - Tw_) / (L_ * D_)), ('2', 'r', float(f'{r2:.2g}')), ('3', '質量', float(f'{m3:.2g}')), ('4', 'r', float(f'{r4:.2g}'))],
      vals=[{'λ': 0.025, 'D': 2.5e-5, 'L': 2.5e6, 'T': 30, 'T_w': 20}, {'λ': 0.03, 'D': 1e-5, 'L': 2e6, 'T': 300, 'T_w': 290}])

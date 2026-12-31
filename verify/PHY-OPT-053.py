# PHY-OPT-053 逃げ水：光線の方程式 d/ds(n dr/ds)=∇n を（近似なしの n で）数値積分し，臨界の角・見える最も遠い点・車の見え方を求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from anscheck import check

n0 = 1.00029
def shoot(theta, h, beta, xmax):
    n = lambda y: n0 * np.sqrt(1 + beta * y)
    dn = lambda y: n0 * beta / (2 * np.sqrt(1 + beta * y))
    def rhs(s, u):
        x, y, px, py = u          # p = n * (dr/ds)
        nn = n(y)
        return [px / nn, py / nn, 0.0, dn(y)]
    hit = lambda s, u: u[1]; hit.terminal = True; hit.direction = -1
    end = lambda s, u: u[0] - xmax; end.terminal = True
    u0 = [0.0, h, n(h) * np.cos(theta), -n(h) * np.sin(theta)]
    return solve_ivp(rhs, [0, 2 * xmax], u0, events=[hit, end], rtol=1e-11, atol=1e-12, max_step=2.0)

def curvature(beta, yv=0.5):
    # 高さ yv で水平な光線の y''（=2k）
    s = shoot(0.0, yv, beta, 50.0)
    x, y = s.y[0], s.y[1]
    c = np.polyfit(x[x < 20], y[x < 20], 2)
    return c[0]

h, beta = 1.6, 4.0e-5
def hits(theta):
    s = shoot(theta, h, beta, 5000.0)
    return len(s.t_events[0]) > 0, (s.y_events[0][0][0] if len(s.t_events[0]) else None)
lo, hi = 1e-4, 2e-2
for _ in range(60):
    mid = (lo + hi) / 2
    if hits(mid)[0]: hi = mid
    else: lo = mid
thc = hi; Dfar = hits(hi * (1 + 1e-9))[1]
# (3) x=L での高さ（角 θ の光線）
def y_at(theta, L=600.0):
    s = shoot(theta, h, beta, L)
    if len(s.t_events[0]): return -1.0
    return s.y_events[1][0][1]
ymin = y_at(lo)
th_top = brentq(lambda t: y_at(t) - 1.5, 1e-4, thc * 0.999)
print('θc', thc, 'D', Dfar, '最も低い点', ymin, '上端の角', th_top)
check(__file__, [('1', 'k', lambda s: curvature(s['β']))], vals=[{'β': 4.0e-5}, {'β': 1.0e-4}], tol=2e-3,
      skip={('2', 'θ_c'): '下で照合', ('2', 'D'): '下で照合', ('3', '高さ'): '下で照合', ('3', '角'): '下で照合'})
check(__file__, [('2', 'θ_c', thc), ('2', 'D', Dfar), ('3', '高さ', ymin), ('3', '角', th_top)], vals={}, tol=3e-3,
      skip={('1', 'k'): '上で照合'})

# レール上の棒＋ばね＋抵抗＋交流電源：m dv/dt = -kx + B d I、I = (Vs - B d v)/R（線形の方程式）
#  (1)(2)(3) は固有値と複素振幅で厳密に、(4) は数値積分（Ωτ を変えて Ωτ→∞ へ外挿）で解き直す
import numpy as np
from scipy.integrate import solve_ivp

def exact(s):
    m, k, B, d, R, V0 = s['m'], s['k'], s['B'], s['d'], s['R'], s['V_0']
    g = (B*d)**2/R; W0 = np.sqrt(k/m)
    lam = np.linalg.eigvals(np.array([[0, 1], [-k/m, -g/m]]))
    tau = -1/lam[0].real                                     # 振幅の減衰：e^{Re λ t}
    xh = (B*d*V0/R)/(k - m*W0**2 + 1j*g*W0)                  # 定常解 x = Im(xh e^{iΩt})
    beta = abs(xh)
    Ih = (V0 - B*d*1j*W0*xh)/R                               # 定常状態の電流の複素振幅
    return dict(tau=tau, beta=beta, I=abs(Ih))

def energies(s, R):
    m, k, B, d, V0 = s['m'], s['k'], s['B'], s['d'], s['V_0']
    W0 = np.sqrt(k/m); P = 2*np.pi/W0; tau = 2*m*R/(B*d)**2
    Vs = lambda t: V0*np.sin(W0*t)
    def f(t, y):
        x, v, W, Q = y; I = (Vs(t) - B*d*v)/R
        return [v, (-k*x + B*d*I)/m, Vs(t)*I, R*I*I]
    T = 18*tau
    r = solve_ivp(f, [0, T], [0, 0, 0, 0], rtol=1e-10, atol=1e-14, max_step=P/25, dense_output=True)
    ts = np.linspace(T-P, T, 400); v = r.sol(ts)[1]
    return np.array([r.y[3, -1], 0.5*m*np.max(v)**2, r.y[2, -1]]), W0*tau

def limit(s):
    m, k, B, d = s['m'], s['k'], s['B'], s['d']
    W0 = np.sqrt(k/m)
    out = []
    for wt in (40, 80):                                      # Ωτ = 40, 80
        R = wt*(B*d)**2/(2*m*W0); e, _ = energies(s, R); out.append(e)
    a, b = out
    ext = 2*b - a                                            # 1/(Ωτ) の1次まで消す外挿
    assert np.all(np.abs(b/ext - 1) < 2e-2)                  # Ωτ=80 でもすでに 2% 以内
    return dict(Q=ext[0], U=ext[1], W=ext[2])

sets = [{'m': 1.0, 'k': 4.0, 'B': 0.5, 'd': 0.5, 'R': 0.4, 'V_0': 0.2}, {'m': 0.3, 'k': 30.0, 'B': 0.2, 'd': 0.7, 'R': 2.0, 'V_0': 0.1}]
c = {}
def G(key):
    def f(s):
        kk = tuple(sorted(s.items()))
        if kk not in c: c[kk] = {**exact(s), **limit(s)}
        return c[kk][key]
    return f
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'τ', G('tau')), ('2', 'β', G('beta')), ('3', '電流', G('I')), ('4', 'Q_J', G('Q')), ('4', 'U', G('U')), ('4', 'W', G('W')), ('4', 'U/W', lambda s: G('U')(s)/G('W')(s))],
      vals=sets, tol=2e-3)

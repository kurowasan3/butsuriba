# PHY-RIG-030：時間についての運動方程式（並進・回転）を数値積分し，進んだ角・すべりの停止・摩擦による発熱（摩擦力×すべりの速さの積分）を直接求める
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(m, r, R, mu, v0, W0=0.0, th_stop=None):
    I = 0.5*m*r*r
    def rhs(t, y):
        v, W, th, Q = y
        N = m*v*v/R; slip = v - r*W; s = np.sign(slip) if abs(slip) > 1e-14 else 0.0
        F = -mu*N*s                                   # 進む向きの摩擦力
        return [F/m, -F*r/I, v/R, mu*N*abs(slip)]
    ev = lambda t, y: y[0] - r*y[1]; ev.terminal = True
    evs = [ev]
    if th_stop is not None:
        e2 = lambda t, y: y[2] - th_stop; e2.terminal = True; evs.append(e2)
    s = solve_ivp(rhs, [0, 1e4*R/v0], [v0, W0, 0, 0], events=evs, rtol=1e-12, atol=1e-14, dense_output=True)
    return s

def at_theta(v, th):
    s = run(v['m'], v['r'], v['R'], v['μ'], v['v_0'], th_stop=th); return s.y[:, -1]
def deriv(v, k):        # 入った直後（v=v0）の変化の割合を差分で
    s = run(v['m'], v['r'], v['R'], v['μ'], v['v_0']); h = 1e-6*v['R']/v['v_0']
    y1, y0 = s.sol(h), s.sol(0)
    return (y1[k]-y0[k])/h
V = [dict(m=0.17, r=0.038, R=0.9, μ=0.3, v_0=4.0, θ=0.7, Ω_0=0.0),
     dict(m=0.4, r=0.05, R=1.6, μ=0.12, v_0=2.5, θ=1.9, Ω_0=0.0)]
for v in V:
    s = run(v['m'], v['r'], v['R'], v['μ'], v['v_0'])
    vf, Wf, thf, Qf = s.y[:, -1]
    v['_'] = (thf, vf, Qf)
    assert abs(0.5*v['m']*v['v_0']**2 - 0.5*v['m']*vf**2 - 0.25*v['m']*v['r']**2*Wf**2 - Qf) < 1e-9   # エネルギーの収支
RES = {v['m']: v.pop('_') for v in V}
def spun(v):            # (5)：rΩ0 > v0 で入射
    W0 = 1.7*v['v_0']/v['r']
    s = run(v['m'], v['r'], v['R'], v['μ'], v['v_0'], W0=W0); assert s.y[0, -1] > v['v_0']
    return s.y[0, -1], W0
mu_min = 2/np.pi*np.log(1.5)
# μ の最小値：1/4 周でちょうど止まる μ を二分法で
from scipy.optimize import brentq
mu_c = brentq(lambda mu: run(1, 0.04, 1, mu, 1).y[2, -1] - np.pi/2, 0.05, 2)
check(__file__, [
    ('1', 'dv/dt', lambda v: deriv(v, 0)), ('1', 'dΩ/dt', lambda v: deriv(v, 1)),
    ('2', 'v', lambda v: at_theta(v, v['θ'])[0]), ('2', 'rΩ', lambda v: v['r']*at_theta(v, v['θ'])[1]),
    ('3', 'θ_1', lambda v: RES[v['m']][0]), ('3', 'v_1', lambda v: RES[v['m']][1]),
    ('4', 'Q', lambda v: RES[v['m']][2]), ('4', 'μの最小値', float(f'{mu_c:.2g}')),
    ('5', '速さ', lambda v: spun(v)[0]),
], vals=[dict(v, Ω_0=1.7*v['v_0']/v['r'], v=v['v_0']) for v in V], tol=1e-5)   # (1) の v は入った直後の値

# 大気電気：地表の電荷の減衰を微分方程式の数値積分で，高さ方向の電場・電荷を数値積分で求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

eps0, E0, R, e, n0, mu, h = 8.9e-12, 1.0e2, 6.4e6, 1.6e-19, 5.0e8, 1.5e-4, 6.0e3
sig_s = -eps0*E0
Q = 4*np.pi*R**2*sig_s
# 電流：正・負イオンの数密度×電荷×速度を足す（下向き正）
j = n0*e*(mu*E0) + (-n0*e)*(-mu*E0)
I = 4*np.pi*R**2*j
sig0 = j/E0
# 減衰：dQ/dt = 電流（正の電荷が流れこむ）、E = |Q|/(4πR^2 ε0)
s = solve_ivp(lambda t, y: [sig0*(-y[0])/(4*np.pi*R**2*eps0)*4*np.pi*R**2], (0, 2000), [Q], dense_output=True, rtol=1e-10)
tt = np.linspace(0, 2000, 200001); q = s.sol(tt)[0]
tau = tt[np.argmax(q > Q/np.e)]
# 高さ方向
Ez = lambda z: j/(sig0*np.exp(z/h))
V = quad(Ez, 0, 50*h)[0]
z0 = 2300.0; dz = 1e-3
rho = eps0*((-Ez(z0 + dz)) - (-Ez(z0 - dz)))/(2*dz)
col = quad(lambda z: eps0*((-Ez(z + 1e-3)) - (-Ez(z - 1e-3)))/2e-3, 0, 50*h, limit=200)[0]

r2 = lambda x: float(f'{x:.2g}')   # 有効数字2桁に丸めて比べる
N0, ES, MU, E0s, Zs, Hs, EP = sp.symbols('n_0 e μ E_0 z h ε_0', positive=True)
vals = [{N0: n0, ES: e, MU: mu, E0s: E0, Zs: z0, Hs: h, EP: eps0}, {N0: 1.3, ES: 0.7, MU: 2.1, E0s: 1.9, Zs: 0.6, Hs: 1.4, EP: 0.8}]
def prof(v):   # 値の組ごとに数値で：電流密度・E(z)・ρ(z)・柱の電気量
    jj = v[N0]*v[ES]*v[MU]*v[E0s]*2; s0 = jj/v[E0s]
    Ef = lambda z: jj/(s0*np.exp(z/v[Hs]))
    d = 1e-5*v[Hs]
    rr = lambda z: v[EP]*(Ef(z - d) - Ef(z + d))/(2*d)
    return jj, Ef(v[Zs]), rr(v[Zs]), quad(rr, 0, 60*v[Hs], limit=200)[0]
check(__file__, [('1', 'σ_s', r2(sig_s)), ('1', 'Q', r2(Q)), ('2', 'j', lambda v: prof(v)[0]), ('2', 'I', r2(I)), ('2', 'τ', r2(tau)),
                 ('3', 'E(z)', lambda v: prof(v)[1]), ('3', 'V', r2(V)), ('4', 'ρ(z)', lambda v: prof(v)[2]), ('4', '電気量', lambda v: prof(v)[3])], vals=vals, tol=5e-3)

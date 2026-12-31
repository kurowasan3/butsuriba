# 新作（2026-12-31）：ばね振り子に撃力をくり返す（運動方程式を数値積分し，撃力の瞬間に速度を J/m 増やす）
import numpy as np
from scipy.integrate import solve_ivp
def kicks(m, k, J, tau, N):
    w0 = np.sqrt(k/m); y = np.array([0.0, 0.0]); E = []; Wlist = []
    for n in range(N):
        v0 = y[1]; y = y + np.array([0, J/m]); Wlist.append(0.5*m*y[1]**2 - 0.5*m*v0**2)
        E.append(0.5*m*y[1]**2 + 0.5*k*y[0]**2)
        if n < N-1:
            s = solve_ivp(lambda t, z: [z[1], -k/m*z[0]], [0, tau], y, rtol=1e-12, atol=1e-14)
            y = s.y[:, -1]
    return np.array(E), np.array(Wlist)
m0, k0, J0 = 0.8, 3.0, 0.5; T0 = 2*np.pi*np.sqrt(m0/k0); E1 = J0**2/(2*m0)
E, _ = kicks(m0, k0, J0, 1.0, 1); assert abs(E[0]-E1) < 1e-12
taus = np.linspace(0.05, 1.0, 96)*T0
E2 = np.array([kicks(m0, k0, J0, t, 2)[0][-1] for t in taus])
assert abs(taus[np.argmax(E2)]-T0) < 1e-9 and abs(taus[np.argmin(E2)]-T0/2) < 0.011*T0
_, W = kicks(m0, k0, J0, T0/2, 2); assert abs(W[1] + E1) < 1e-9
# (4)(b)：δ = 0.02 → 50 回目で 0，最大はおよそ 1/(πδ)²
d = 0.02; Eb, _ = kicks(m0, k0, J0, T0*(1+d), 60)
first0 = 1 + int(np.argmax(Eb[1:] < 1e-8*E1)) + 1
assert first0 == 50 and abs(Eb.max()/E1 - 1/np.sin(np.pi*d)**2) < 1e-6
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def E_at(V, N, tau): return kicks(V['m'], V['m']*V['ω_0']**2, V['J'], tau, N)[0][-1]
cs = [{'m': 0.8, 'J': 0.5, 'ω_0': 2.0, 'T_0': np.pi, 'τ': 0.9, 'v': -0.4, 'N': 4, 'δ': 0.001}, {'m': 1.7, 'J': 0.2, 'ω_0': 0.5, 'T_0': 4*np.pi, 'τ': 3.1, 'v': 0.3, 'N': 7, 'δ': 0.002}]
def Emax_ratio(dd):
    # 小さな δ：N を 1..1/δ で調べた最大値 ÷ E1（解析式 1/sin² でなく数値の和で）
    th = 2*np.pi*dd; Ns = np.arange(1, int(round(1/dd))+1)
    return np.max(np.abs(np.sin(Ns*th/2)/np.sin(th/2))**2)
assert abs(Emax_ratio(0.02) - Eb.max()/E1) < 1e-6
check(__file__, [('1', 'A_1', lambda V: V['J']/V['m']/V['ω_0']), ('1', 'E_1', lambda V: E_at(V, 1, 1.0)),
  ('2', 'E', lambda V: E_at(V, 2, V['τ'])), ('2', '最大となるτ', lambda V: V['T_0']), ('2', 'E=0となるτ', lambda V: V['T_0']/2),
  ('3', 'W', lambda V: 0.5*V['m']*(V['v']+V['J']/V['m'])**2 - 0.5*V['m']*V['v']**2), ('3', '2回目の仕事', lambda V: -V['J']**2/(2*V['m'])),
  ('4', 'E_N', lambda V: E_at(V, int(V['N']), V['T_0'])), ('4', '0になるN', lambda V: 1/V['δ']), ('4', '最大の倍率', lambda V: Emax_ratio(V['δ'])),
  ('5', 'Nの値', 100), ('5', '倍率の値', Emax_ratio(0.01))], vals=cs, tol=5e-3)

# 半分白い衛星：吸収＝放射の式を数値で解き，回転する衛星は C dT/dt = 吸収(t) − 4πR²σT⁴ を周期状態まで数値積分して
# 平均温度・振幅を測り，温度のずれのもどる時間は緩和の数値積分から求める
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
S, sig, a, R, C, P = 1.4e3, 5.6e-8, 0.20, 0.50, 2.0e4, 60.0
eq = lambda absorbed: brentq(lambda T: absorbed - 4*np.pi*R*R*sig*T**4, 1, 2000, xtol=1e-12)
T0 = eq(S*np.pi*R*R); Tw = eq(a*S*np.pi*R*R); Tb = eq(S*np.pi*R*R)
def absorbed(t):
    psi = 2*np.pi*t/P
    return S*(a*np.pi*R*R/2*(1 + np.cos(psi)) + np.pi*R*R/2*(1 - np.cos(psi)))
f = lambda t, y: [(absorbed(t) - 4*np.pi*R*R*sig*y[0]**4)/C]
sol = solve_ivp(f, [0, 40000], [250.0], rtol=1e-10, atol=1e-10, max_step=1.0, dense_output=True)
ts = np.linspace(40000 - 10*P, 40000, 20001); Ts = sol.sol(ts)[0]
Tr = Ts.mean(); dT = (Ts.max() - Ts.min())/2
# 緩和：平均の吸収で一定，T_r+δ から
g = lambda t, y: [(S*np.pi*R*R*(1 + a)/2 - 4*np.pi*R*R*sig*y[0]**4)/C]
Tr_eq = eq(S*np.pi*R*R*(1 + a)/2)
d0 = 1e-3; s2 = solve_ivp(g, [0, 500], [Tr_eq + d0], rtol=1e-12, atol=1e-14)
tau = -500/np.log((s2.y[0][-1] - Tr_eq)/d0)
print(T0, Tw, Tb, Tr, Tr_eq, dT, tau)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
V = [{'S': S, 'σ': sig, 'a': a, 'R': R, 'C': C, 'P': P, 'T_r': Tr_eq}, {'S': 900.0, 'σ': 5.67e-8, 'a': 0.3, 'R': 1.2, 'C': 7e4, 'P': 30.0, 'T_r': 230.0}]
def dT_sim(v):
    if v['S'] == S: return dT
    S2, a2, R2, C2, P2 = v['S'], v['a'], v['R'], v['C'], v['P']
    ab = lambda t: S2*np.pi*R2*R2*((1 + a2)/2 - (1 - a2)/2*np.cos(2*np.pi*t/P2))
    s = solve_ivp(lambda t, y: [(ab(t) - 4*np.pi*R2*R2*v['σ']*y[0]**4)/C2], [0, 3e5], [220.0], rtol=1e-10, atol=1e-10, max_step=0.5, dense_output=True)
    tt = np.linspace(3e5 - 10*P2, 3e5, 20001); yy = s.sol(tt)[0]
    return (yy.max() - yy.min())/2
def tau_sim(v):
    k = 16*np.pi*v['R']**2*v['σ']   # 平均の吸収を T_r で放射とつり合うように置いて緩和させる
    Pin = 4*np.pi*v['R']**2*v['σ']*v['T_r']**4
    s = solve_ivp(lambda t, y: [(Pin - 4*np.pi*v['R']**2*v['σ']*y[0]**4)/v['C']], [0, 50], [v['T_r'] + 1e-4], rtol=1e-12, atol=1e-15)
    return -50/np.log((s.y[0][-1] - v['T_r'])/1e-4)
check(__file__, [('1', 'T_0', lambda v: (v['S']*np.pi/(4*np.pi*v['σ']))**0.25 if v['S'] != S else T0),
                 ('4', 'ΔT', dT_sim), ('5', 'τ', tau_sim)], vals=V, tol=2e-3,
      skip={('1', 'T_0の値'): '下で丸めた値と照合', ('2', 'T_w'): '下で照合', ('2', 'T_b'): '下で照合', ('3', 'T_r'): '下で照合', ('4', 'ΔTの値'): '下で照合'})
check(__file__, [('1', 'T_0の値', T0), ('2', 'T_w', Tw), ('2', 'T_b', Tb), ('3', 'T_r', Tr), ('4', 'ΔTの値', dT)], vals=V[:1], tol=2.5e-2,
      skip={('1', 'T_0'): '上で照合', ('4', 'ΔT'): '上で照合', ('5', 'τ'): '上で照合'})

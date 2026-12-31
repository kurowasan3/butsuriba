# ゴム風船：外の圧力 P ごとに状態方程式と膜の圧力差から λ を数値で解き，浮力=重力となる P を探す
import numpy as np, sympy as sp
from scipy.optimize import brentq, minimize_scalar
K, a, q, n, Ma, g, lam = sp.symbols('K a q n M_a g lambda', positive=True)
def solve_lam(P, Kv, av):          # (P + K(λ-1)/λ^3) λ^3 = K a, λ>=1（たるんでいれば λ<1）
    h = lambda l: (P + Kv*(l - 1)/l**3)*l**3 - Kv*av
    return brentq(h, 1.0, 1e3) if h(1.0) < 0 else None
def buoy_ratio(P, Kv, av):         # 浮力 / (n M_a g) = P/(P+ΔP)
    l = solve_lam(P, Kv, av)
    return 1.0 if l is None else P/(P + Kv*(l - 1)/l**3)
def float_state(Kv, av, qv):
    Pf = brentq(lambda P: buoy_ratio(P, Kv, av) - qv, 1e-9*Kv, Kv*av*(1 - 1e-12))
    return Pf, solve_lam(Pf, Kv, av)
r = minimize_scalar(lambda l: -(l - 1)/l**3, bounds=(1, 10), method='bounded')
# (2) 浮力を λ で：P を決めて λ を解き，比を数値で
def F_num(s):
    Kv, av, l = float(s[K]), float(s[a]), float(s[lam])
    P = Kv*av/l**3 - Kv*(l - 1)/l**3       # その λ になる外の圧力
    return float(s[n]*s[Ma]*s[g])*P/(P + Kv*(l - 1)/l**3)
lf = lambda s: float_state(float(s[K]), float(s[a]), float(s[q]))[1]
Pf = lambda s: float_state(float(s[K]), float(s[a]), float(s[q]))[0]
P1 = 2.7e4*2
Pf3, lf3 = float_state(2.7e4, 2.0, 0.5)
eps = 1e-6
dl = (np.log(float_state(2.7e4, 2*(1 + eps), 0.5)[0]) - np.log(float_state(2.7e4, 2*(1 - eps), 0.5)[0]))/(2*eps)
print(r.x, -r.fun, Pf3, lf3, dl)
# 符号が λ_f=3/2 で変わることを確かめる
for av, qv in [(0.8, 0.5), (1.2, 0.5), (3.0, 0.6)]:
    l0 = float_state(1.0, av, qv)[1]
    d = np.log(float_state(1.0, av*1.001, qv)[0]) - np.log(float_state(1.0, av*0.999, qv)[0])
    assert (d < 0) == (l0 > 1.5)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{K: 1.7, a: 2.3, q: 0.4, n: 1.2, Ma: 0.9, g: 1.4, lam: 1.6}, {K: 3.1, a: 0.9, q: 0.7, n: 0.5, Ma: 2.2, g: 0.8, lam: 1.2}]
check(__file__, [('1', 'λ', r.x), ('1', '最大値', lambda s: -r.fun*float(s[K])), ('2', 'F', F_num), ('2', 'λ_f', lf), ('2', 'P_f', Pf)], vals=vals, tol=1e-6,
      skip={('3', 'P_1'): '下で照合', ('3', 'λ_f'): '下で照合', ('3', 'P_f'): '下で照合', ('4', '比'): '下で照合'})
check(__file__, [('3', 'P_1', P1), ('3', 'λ_f', lf3), ('3', 'P_f', float(f'{Pf3:.2g}')), ('4', '比', dl)], tol=1e-5,
      skip={('1', 'λ'): '上で照合', ('1', '最大値'): '上で照合', ('2', 'F'): '上で照合', ('2', 'λ_f'): '上で照合', ('2', 'P_f'): '上で照合'})

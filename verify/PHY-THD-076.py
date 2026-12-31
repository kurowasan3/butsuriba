# 断熱ポンプ：各回のピストンを引く過程を dU = -p dV の常微分方程式として数値積分し，回数・圧力・温度を照合
import numpy as np
from scipy.integrate import solve_ivp
def stroke(p, T, V, a, g=1.4):
    n = p*V/T            # R=1
    Cv = 1/(g - 1)
    sol = solve_ivp(lambda Vt, y: [-(n*y[0]/Vt)/(n*Cv)], [V, (1 + a)*V], [T], rtol=1e-11, atol=1e-13)
    T2 = sol.y[0, -1]; p2 = n*T2/((1 + a)*V)
    return p2, T2
def run(p0, T0, a, k, iso=False):
    p, T = p0, T0
    for _ in range(int(round(k))):
        if iso: p = p/(1 + a)
        else: p, T = stroke(p, T, 1.0, a)
    return p, T
vals = [dict(p_0=1.3, T_0=2.1, α=0.3, k=3), dict(p_0=0.8, T_0=1.4, α=0.55, k=5)]
def ratio(s):
    p, T = run(s['p_0'], s['T_0'], s['α'], 1); return (p/T)/(s['p_0']/s['T_0'])
def need(iso):
    k = 0; p = 1.0
    while True:
        k += 1; p, _ = run(1.0, 1.0, 0.25, k, iso)
        if p <= 0.1: return k
kiso, kad = need(True), need(False)
p8, T8 = run(1.0, 1.0, 0.25, kad); back = p8/T8
print(kiso, kad, back)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'p_1', lambda s: run(s['p_0'], s['T_0'], s['α'], 1)[0]), ('1', 'T_1', lambda s: run(s['p_0'], s['T_0'], s['α'], 1)[1]),
                 ('2', '物質量の倍率', ratio), ('2', 'p_k', lambda s: run(s['p_0'], s['T_0'], s['α'], s['k'])[0]), ('2', 'T_k', lambda s: run(s['p_0'], s['T_0'], s['α'], s['k'])[1])],
      vals=vals, tol=1e-7, skip={('3', '等温'): '下で照合', ('3', '断熱'): '下で照合', ('4', '倍率'): '下で照合'})
check(__file__, [('3', '等温', kiso), ('3', '断熱', kad), ('4', '倍率', float(f'{back:.2g}'))], tol=1e-9,
      skip={('1', 'p_1'): '上で照合', ('1', 'T_1'): '上で照合', ('2', '物質量の倍率'): '上で照合', ('2', 'p_k'): '上で照合', ('2', 'T_k'): '上で照合'})

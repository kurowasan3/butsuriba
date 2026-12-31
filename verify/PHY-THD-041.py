# 気球：浮力を ρ_air V g から直接計算し，つり合いの高さを数値で解き，振動周期は数値微分で求めて照合
import sympy as sp, math
from scipy.optimize import brentq
n, M, g, T, T0, m, p0, R, Vm = sp.symbols('n M g T T_0 m p_0 R V_max', positive=True)
def num(v):
    H = v['R'] * v['T_0'] / (v['M'] * v['g'])
    p = lambda h: v['p_0'] * math.exp(-h / H)
    Tad = lambda h: v['T_0'] * (p(h) / v['p_0']) ** 0.4            # 地上 T0 から断熱
    buoy = lambda h, Tg: (p(h) * v['M'] / (v['R'] * v['T_0'])) * (v['n'] * v['R'] * Tg / p(h)) * v['g']
    h1 = brentq(lambda h: buoy(h, Tad(h)) - v['m'] * v['g'], 0, 50 * H)
    e = 1e-3 * H
    K = -(buoy(h1 + e, Tad(h1 + e)) - buoy(h1 - e, Tad(h1 - e))) / (2 * e)
    h2 = brentq(lambda h: p(h) * v['M'] / (v['R'] * v['T_0']) * v['V_max'] * v['g'] - v['m'] * v['g'], 0, 80 * H)
    return dict(h1=h1, p1=p(h1), K=K, tau=2 * math.pi * math.sqrt(v['m'] / K), h2=h2)
V = [dict(n=3.0, M=0.029, g=9.8, T=250.0, T_0=290.0, m=0.06, p_0=1.0e5, R=8.31, V_max=0.2),
     dict(n=1.7, M=0.031, g=9.7, T=300.0, T_0=260.0, m=0.03, p_0=0.9e5, R=8.3, V_max=0.5)]
res = [num(v) for v in V]
sym = dict(n=n, M=M, g=g, T=T, T_0=T0, m=m, p_0=p0, R=R, V_max=Vm)
vals = [{sym[k]: x for k, x in v.items()} for v in V]
tau_num = 2 * math.pi * math.sqrt(5 * 8.3 * 290 / (2 * 2.9e-2 * 9.8 ** 2))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# anscheck は値の組を渡して呼ぶので，その組の数値解を返す
def F(key):
    def f(s):
        for i, vv in enumerate(vals):
            if all(abs(float(s[k]) - float(vv[k])) < 1e-12 for k in vv): return res[i][key]
        raise KeyError
    return f
check(__file__, [('1', 'F', lambda s: float(((p0 * M / (R * T0)) * (n * R * T / p0) * g).subs(s))),
                 ('2', 'p_1', F('p1')), ('2', 'h_1', F('h1')), ('3', 'K', F('K')), ('3', 'τ', F('tau')),
                 ('3', 'τ の値', float(f'{tau_num:.2g}')), ('4', 'h_2', F('h2'))], vals=vals, tol=1e-5)

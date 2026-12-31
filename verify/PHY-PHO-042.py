# PHY-PHO-042：2準位原子の飽和吸収。占有率は時間発展を数値で解いて定常値を，透過は z について数値積分
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

def x_steady(a, b, j):
    sol = solve_ivp(lambda t, y: [(1-y[0])*b*j-y[0]*(b*j+a)], [0, 200/(a+2*b*j)], [0.0], rtol=1e-12, atol=1e-14)
    return sol.y[0, -1]

def loss_rate(rho, a, b, j):   # 層あたり：吸収 − 誘導放出（同じ向きの光子は j に数える）
    x = x_steady(a, b, j); return rho*b*j*((1-x)-x)

def transmit(rho, a, b, L, j0):
    sol = solve_ivp(lambda z, y: [-rho*b*y[0]*a/(a+2*b*y[0])], [0, L], [j0], rtol=1e-12, atol=1e-14*j0)
    return sol.y[0, -1]

# 弱い光での透過率 e^-3 の物質，j_s=a/2b
a_, b_ = 2.0, 0.5; js = a_/(2*b_); rho_ = 3.0; L_ = 3/(rho_*b_)
T1 = transmit(rho_, a_, b_, L_, js)/js
T100 = transmit(rho_, a_, b_, L_, 100*js)/(100*js)
Tw = transmit(rho_, a_, b_, L_, 1e-6*js)/(1e-6*js)
assert abs(T1-0.12) < 0.003, T1
print(f'T(j_s)={T1:.4f}  T(100j_s)={T100:.4f}  弱い光={Tw:.4f}  比={T100/Tw:.2f}')
# 強い光の極限で減る割合が ρa/2 に近づくこと，x<1/2
assert abs(loss_rate(1.3, 0.7, 2.0, 1e7)-1.3*0.7/2) < 1e-4 and x_steady(0.7, 2.0, 1e7) < 0.5

import sympy as sp, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
a, b, j, rho, L, j0, jL, js_ = sp.symbols('a b j rho L j_0 j_L j_s', positive=True)
sets = [{a: 1.3, b: 0.7, j: 2.1, rho: 0.9, L: 1.4, j0: 2.5, jL: 0.8, js_: 1.2}, {a: 0.6, b: 1.8, j: 0.4, rho: 1.7, L: 0.6, j0: 0.9, jL: 0.3, js_: 0.5}]
f = lambda s, *k: [float(s[q]) for q in k]
def rate(s):   # j_s を与えられた値に合わせて a=2 b j_s として計算
    bb, jj, rr, jss = f(s, b, j, rho, js_); return loss_rate(rr, 2*bb*jss, bb, jj)
def rhobL(s):  # 入口 j0・出口 jL を与えたとき，その減少に必要な ρbL を数値積分で
    j00, jLL, jss = f(s, j0, jL, js_); bb = 1.0; aa = 2*bb*jss
    from scipy.integrate import quad
    return quad(lambda y: (aa+2*bb*y)/(aa*bb*y), jLL, j00)[0]*bb
check(__file__, [('1', 'x', lambda s: x_steady(*f(s, a, b, j))), ('2', '減る割合', rate), ('2', '極限', lambda s: float(s[rho])*float(s[a])*x_steady(*f(s, a, b), 1e9)),
                 ('3', '透過率', lambda s: transmit(*f(s, rho, a, b, L), 1e-7)/1e-7), ('3', 'ρbL', rhobL)], vals=sets, tol=2e-5,
      skip={('4', '透過率'): '下で照合', ('5', '倍'): '下で照合'})
check(__file__, [('4', '透過率', T100), ('5', '倍', T100/Tw)], vals={}, tol=3e-2,
      skip={(p, k): '上で照合' for p, k in [('1', 'x'), ('2', '減る割合'), ('2', '極限'), ('3', '透過率'), ('3', 'ρbL')]})

# 有限の熱伝達をもつ可逆機関：T_1, T_2 を2変数として，可逆条件のもとで出力を数値的に最大化する
import numpy as np, sympy as sp
from scipy.optimize import brentq, minimize_scalar
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def state(TH, TL, K, T1):
    # 可逆条件 Q1/T1 = Q2/T2 を T2 について数値で解く
    f = lambda T2: K * (TH - T1) / T1 - K * (T2 - TL) / T2
    T2 = brentq(f, TL, T1)
    Q1 = K * (TH - T1); Q2 = K * (T2 - TL)
    return T2, Q1, Q2
def best(TH, TL, K):
    lo = (TH + TL) / 2 + 1e-9   # T1 > (TH+TL)/2 でないと T2 < T1 にならない
    res = minimize_scalar(lambda T1: -(lambda s: s[1] - s[2])(state(TH, TL, K, T1)), bounds=(lo, TH - 1e-9), method='bounded', options={'xatol': 1e-10})
    T1 = res.x; T2, Q1, Q2 = state(TH, TL, K, T1)
    return T1, T2, Q1 - Q2, (Q1 - Q2) / Q1
T1, T2, P, eta = best(900, 400, 2.0e4); print(T1, T2, P, eta)
# (1)(2) をランダムな T1 で確認
for T1x in [700, 800, 850]:
    T2x, Q1, Q2 = state(900, 400, 2e4, T1x)
    assert abs(900 / T1x + 400 / T2x - 2) < 1e-9
    r = T2x / T1x
    assert abs((Q1 - Q2) - 1e4 * (1300 - r * 900 - 400 / r)) < 1e-4
TH, TL, K, r = sp.symbols('T_H T_L K r')
vals = [{'T_H': 900, 'T_L': 400, 'K': 2e4, 'r': 0.7}, {'T_H': 1500, 'T_L': 300, 'K': 3.0, 'r': 0.55}]
def Pr(s):
    T1x = (s['T_H'] + s['T_L'] / s['r']) / 2   # (1) の関係を使わずに，r を与えて T1 を数値で決める
    T1x = brentq(lambda T: state(s['T_H'], s['T_L'], s['K'], T)[0] / T - s['r'], (s['T_H'] + s['T_L']) / 2 + 1e-9, s['T_H'] - 1e-9)
    T2x, Q1, Q2 = state(s['T_H'], s['T_L'], s['K'], T1x); return Q1 - Q2
bs = lambda k: (lambda s: best(s['T_H'], s['T_L'], s['K'])[k])
check(__file__, [('2', 'η', 1 - r), ('2', 'P', Pr), ('3', 'r', lambda s: bs(1)(s) / bs(0)(s)), ('3', 'η^*', bs(3)), ('3', 'P_max', bs(2)),
                 ('4', 'η^*', eta), ('4', 'P_max', P), ('4', 'T_1', T1), ('4', 'T_2', T2)], vals=vals, tol=1e-5)

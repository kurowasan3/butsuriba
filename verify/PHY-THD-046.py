# スターリングサイクル：各過程を ∫p dV の数値積分と内部エネルギーで求め，効率と極限を数値で確かめる
import math, sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq
def cycle(TH, TL, r, n=1.0, R=1.0, V0=1.0):
    W_AB = quad(lambda V: n * R * TH / V, V0, r * V0)[0]; W_CD = quad(lambda V: n * R * TL / V, r * V0, V0)[0]
    dU = 1.5 * n * R * (TH - TL)
    return dict(AB=W_AB, BC=-dU, CD=W_CD, DA=dU, W=W_AB + W_CD)
c = cycle(2.0, 1.0, 4.0)          # p0 V0 = nRT0 = 1
eta = c['W'] / (c['AB'] + c['DA']); eta3 = c['W'] / c['AB']
eps = brentq(lambda e: c['W'] / (c['AB'] + (1 - e) * c['DA']) - 0.40, 0, 1)
def eta_r(TH, TL, r):
    cc = cycle(TH, TL, r); return cc['W'] / (cc['AB'] + cc['DA'])
assert abs(eta_r(3, 1, 1e12) - 2 / 3) < 0.05 and eta_r(3, 1, 1e12) < 2 / 3
r2 = lambda x: float(f'{x:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
p0, V0, T0, TH, TL, r = sp.symbols('p_0 V_0 T_0 T_H T_L r', positive=True)
k = lambda x: x * p0 * V0
vals = [{p0: 1.2, V0: 0.8, T0: 300, TH: 500, TL: 300, r: 3.0}, {p0: 2.0, V0: 0.3, T0: 250, TH: 800, TL: 350, r: 7.5}]
er = lambda s: eta_r(float(s[TH]), float(s[TL]), float(s[r]))
# 極限は数値で r→∞ にすると収束が遅い（1/log r）ので，記号で極限をとって照合する
lim = sp.limit((TH - TL) * sp.log(r) / (TH * sp.log(r) + sp.Rational(3, 2) * (TH - TL)), r, sp.oo)
check(__file__, [('1', 'T_A', 2 * T0), ('1', 'T_C', T0), ('1', 'Q_AB', k(c['AB'])), ('1', 'Q_BC', k(c['BC'])), ('1', 'Q_CD', k(c['CD'])), ('1', 'Q_DA', k(c['DA'])),
                 ('2', 'W', k(c['W'])), ('2', 'η', eta), ('2', 'η の値', r2(eta)), ('3', 'Q_in', k(c['AB'])), ('3', "η'", eta3),
                 ('4', 'ε', r2(eps)), ('5', 'η(r)', er), ('5', '極限', lim)], vals=vals, tol=1e-6)

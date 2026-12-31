# 水蒸気蒸留：表を補間して p_W+p_X=p0 となる温度を数値で探し，分圧比から組成・必要な水と熱を求める
import numpy as np, sympy as sp
from scipy.optimize import brentq
t = np.array([80, 85, 90, 95, 100.]); pW = np.array([4.7, 5.8, 7.0, 8.5, 10.1]); pX = np.array([1.9, 2.4, 3.0, 3.7, 4.5])
tb = brentq(lambda x: np.interp(x, t, pW) + np.interp(x, t, pX) - 10.0, 80, 100)
a, b = np.interp(tb, t, pX), np.interp(tb, t, pW)
from fractions import Fraction
mol = Fraction(a).limit_denominator(100)/Fraction(b).limit_denominator(100)
mass = mol*Fraction(126, 18)
mW = 60/float(mass); Q = mW*2.3e3 + 60*3.0e2
print(tb, mol, mass, mW, Q)
p0, px, MW, MX = sp.symbols('p_0 p_X M_W M_X', positive=True)
gen = (p0 - px)*MW/(px*MX)
assert abs(float(gen.subs({p0: 10, px: 3, MW: 18, MX: 126})) - mW/60) < 1e-12
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', '温度', tb), ('2', '物質量の比', [mol.numerator, mol.denominator]), ('2', '質量の比', [mass.numerator, mass.denominator]),
                 ('3', '水の質量', mW), ('3', '熱量', float(f'{Q:.2g}')), ('4', '水の質量', gen)],
      vals=[{p0: 1.0e5, px: 3.0e4, MW: 18, MX: 126}, {p0: 2.3, px: 0.4, MW: 1.7, MX: 3.1}], tol=1e-6)

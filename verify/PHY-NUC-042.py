# 液滴模型の非対称分裂：Q(x) をそのまま数値で評価し，展開係数を数値微分，最大の位置を数値で探す
import numpy as np, sympy as sp
from scipy.optimize import brentq, minimize_scalar
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def Qnum(x, Es, Ec, A=240.0, Z=94.0):
    # 定数から直接：E = a_s A^{2/3} + a_c Z^2 / A^{1/3}（体積の項は差で消えることも確かめる）
    a_s = Es / A**(2/3); a_c = Ec * A**(1/3) / Z**2; a_v = 15.7
    E = lambda AA, ZZ: -a_v*AA + a_s*AA**(2/3) + a_c*ZZ**2/AA**(1/3)
    return E(A, Z) - E(x*A, x*Z) - E((1 - x)*A, (1 - x)*Z)
Es0, Ec0 = 690.0, 1010.0
Q_half = Qnum(0.5, Es0, Ec0)
h = 1e-4
C_num = -(Qnum(0.5 + h, Es0, Ec0) - 2*Q_half + Qnum(0.5 - h, Es0, Ec0)) / (2*h*h)
C_formula = 4/9*2**(-2/3)*(5*Ec0 - 2*Es0)
assert abs(C_num - C_formula)/C_formula < 1e-4
dQ_exact = Q_half - Qnum(0.4, Es0, Ec0)
dQ_approx = 4/9*0.63*(5*Ec0 - 2*Es0)*0.01
print('Q(1/2)', Q_half, ' ΔQ 正確', dQ_exact, ' 近似', dQ_approx)
assert abs(dQ_exact - dQ_approx)/dQ_exact < 0.1
# χ_1：x=1/2 が最大から最小に変わる境目
chi1 = brentq(lambda c: -(Qnum(0.5+h, 1, c) - 2*Qnum(0.5, 1, c) + Qnum(0.5-h, 1, c)), 0.1, 1.0)
chi0 = brentq(lambda c: Qnum(0.5, 1, c), 0.1, 2.0)
assert abs(chi1 - 0.4) < 1e-4 and chi0 > chi1
# χ>χ0 の範囲で最大はつねに x=1/2
for c in [0.71, 1.0, 1.46, 3.0]:
    r = minimize_scalar(lambda x: -Qnum(x, 1, c), bounds=(0.05, 0.95), method='bounded')
    assert abs(r.x - 0.5) < 1e-3
x, E_s, E_c = sp.symbols('x E_s E_c', positive=True)
Qsym = E_s*(1 - x**sp.Rational(2, 3) - (1 - x)**sp.Rational(2, 3)) + E_c*(1 - x**sp.Rational(5, 3) - (1 - x)**sp.Rational(5, 3))
vals = [{x: 0.3, E_s: 1.2, E_c: 2.1}, {x: 0.7, E_s: 0.5, E_c: 0.8}]
assert all(abs(float(Qsym.subs(v)) - Qnum(float(v[x]), float(v[E_s]), float(v[E_c]))) < 1e-9 for v in vals)
check(__file__, [('1', 'Q(x)', Qsym), ('3', 'C', sp.Rational(4, 9)*2**sp.Rational(-2, 3)*(5*E_c - 2*E_s)), ('3', 'χ_1', chi1)], vals=vals, tol=1e-4,
      skip={('2', 'Q'): '下で比べる', ('4', 'ΔQ'): '下で比べる', ('5', 'χ_0'): '下で比べる'})
check(__file__, [('2', 'Q', Q_half), ('4', 'ΔQ', dQ_approx), ('5', 'χ_0', chi0)], vals=vals, tol=4e-2,
      skip={('1', 'Q(x)'): '上で比べた', ('3', 'C'): '上で比べた', ('3', 'χ_1'): '上で比べた'})

# 電子衝突分光：ボーア模型を SymPy で解き直し，観測した段の位置に合う (Z, 準位) の組を総当たりで探す
import sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

m, v, r, k, e, h, Z, n = sp.symbols('m v r k e h Z n', positive=True)
sol = sp.solve([m*v**2/r - k*Z*e**2/r**2, m*v*r - n*h/(2*sp.pi)], [v, r], dict=True)[0]
rn = sol[r]; En = sp.simplify(m*sol[v]**2/2 - k*Z*e**2/rn)
a0 = rn.subs({Z: 1, n: 1}); EH = -En.subs({Z: 1, n: 1})
a_0, E_H, V_A = sp.symbols('a_0 E_H V_A', positive=True)
rn_ans = sp.simplify(rn / a0) * a_0
En_ans = sp.simplify(En / EH) * E_H
Vn = V_A - (En_ans - En_ans.subs(n, 1)) / e
# 段 1.6, 9.2, 50.0 V（50 V は弾性）を説明する Z を探す
EHv = 13.6; found = []
for Zt in range(1, 6):
    steps = sorted(50.0 - Zt**2*EHv*(1 - 1/nn**2) for nn in range(2, 200) if Zt**2*EHv*(1 - 1/nn**2) <= 50.0)
    if len(steps) == 2 and all(abs(a - b) < 0.06 for a, b in zip(steps, [1.6, 9.2])):
        found.append(Zt)
assert found == [2], found
VR_lim = 60.0 - 4*EHv
# 弾性正面衝突
M, v0, v1, V = sp.symbols('M v_0 v_1 V')
s = sp.solve([m*v0 - m*v1 - M*V, sp.Rational(1, 2)*m*v0**2 - sp.Rational(1, 2)*m*v1**2 - sp.Rational(1, 2)*M*V**2], [v1, V], dict=True)
s = [x for x in s if x[V] != 0][0]
frac = sp.simplify((M*s[V]**2) / (m*v0**2))
val = frac.subs(M, 7.3e3*m)
assert float(val) * 50 < 0.03
vals = [{a_0: 0.7, E_H: 1.3, Z: 3.0, n: 2.0, e: 0.6, V_A: 9.0, m: 1.0, M: 5.0},
        {a_0: 1.9, E_H: 0.4, Z: 2.0, n: 5.0, e: 1.7, V_A: 3.0, m: 0.3, M: 2.2}]
check(__file__, [('1', 'r_n', rn_ans), ('1', 'E_n', En_ans), ('2', 'V_n', Vn), ('3', 'Z', found[0]),
                 ('4', 'V_R', VR_lim), ('5', 'ΔK/K', frac)], vals=vals, tol=1e-6,
      skip={('5', '値'): '数値（下で別に比べる）'})
check(__file__, [('5', '値', val)], vals=vals, tol=1e-2, skip={('1', 'r_n'): '上で比べた', ('1', 'E_n'): '上で比べた', ('2', 'V_n'): '上で比べた', ('3', 'Z'): '上で比べた', ('4', 'V_R'): '上で比べた', ('5', 'ΔK/K'): '上で比べた'})

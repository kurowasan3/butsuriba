# ベルテロ気体：∂p/∂V=∂²p/∂V²=0 を SymPy で解いて臨界点を求め（3重解の方法とは別の道筋），
# 換算式は元の式に数値を入れて比べ，ボイル温度は級数展開，κ は臨界体積で数値微分して求める
import sympy as sp
a, b, R, V, T, t, v = sp.symbols('a b R V T t v', positive=True)
p = R*T/(V - b) - a/(T*V**2)
sol = sp.solve([sp.diff(p, V), sp.diff(p, V, 2)], [V, T], dict=True)
sol = [s for s in sol if s[V].is_positive and s[T].is_positive][0]
Vc, Tc = sp.simplify(sol[V]), sp.simplify(sol[T])
pc = sp.simplify(p.subs({V: Vc, T: Tc}))
Z = sp.simplify(pc*Vc/(R*Tc))
pr = sp.simplify(p.subs({T: t*Tc, V: v*Vc})/pc)
ser = sp.series((p*V/(R*T)).subs(V, 1/sp.Symbol('x')), sp.Symbol('x'), 0, 2).removeO().subs(sp.Symbol('x'), 1/V)
TB = sp.solve(sp.Eq(b - a/(R*T**2), 0), T)[0]
print(Vc, Tc, pc, Z, sp.simplify(TB/Tc))
pcs = sp.Symbol('p_c')
def kappa(sv):
    av, bv, Rv, tv = (float(sv[k]) for k in (a, b, R, t))
    Vcn, Tcn, pcn = (float(e.subs({a: av, b: bv, R: Rv})) for e in (Vc, Tc, pc))
    pf = sp.lambdify(V, p.subs({a: av, b: bv, R: Rv, T: tv*Tcn}), 'mpmath')
    import mpmath as mp
    mp.mp.dps = 40
    dpdV = mp.diff(pf, Vcn)
    return float(-1/(Vcn*dpdV))
vals = [{a: 1.3, b: 0.4, R: 0.9, t: 1.000001, v: 1.7, T: 2.1, V: 3.3}, {a: 0.7, b: 1.1, R: 1.6, t: 1.000002, v: 0.8, T: 0.6, V: 5.0}]
for d in vals: d[pcs] = float(pc.subs({a: d[a], b: d[b], R: d[R]}))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'V_c', Vc), ('1', 'T_c', Tc), ('1', 'p_c', pc), ('2', '比', Z), ('2', 'p_r', pr),
                 ('3', 'pV/(RT)', ser), ('3', 'T_B', TB), ('3', 'T_B/T_c', TB/Tc), ('4', 'κ', kappa)], vals=vals, tol=1e-4)

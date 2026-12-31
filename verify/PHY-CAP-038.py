# ランダウ型のエネルギー：数値最小化で分極と小信号の応答を求める
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar, brentq
al, b, T, Tc, e0 = sp.symbols('alpha b T T_c epsilon_0', positive=True)
def Pmin(a_, b_, T_, Tc_, E_, start):
    # dG/dP=0 の根のうち G の極小（start>0 なら正の側，start=0 なら唯一の根）
    dG = lambda P: 2*a_*(T_ - Tc_)*P + 4*b_*P**3 - E_
    d2 = lambda P: 2*a_*(T_ - Tc_) + 12*b_*P**2
    if start:
        lo = np.sqrt(max(a_*(Tc_ - T_), 0)/(6*b_)) + 1e-12   # 変曲点より外側
        P = brentq(dG, lo, 10.0)
    else:
        P = brentq(dG, -10.0, 10.0)
    assert d2(P) > 0
    return P
an, bn, Tcn, e0n = 1.3, 0.7, 2.0, 0.9
# (1) T<Tc
Tn = 1.4; Ps = Pmin(an, bn, Tn, Tcn, 0.0, 0.8)
assert abs(Ps - np.sqrt(an*(Tcn - Tn)/(2*bn))) < 1e-9
# (2)(4) 小信号
def chi(Tn, start):
    E = 1e-7
    P0 = Pmin(an, bn, Tn, Tcn, 0.0, start); P1 = Pmin(an, bn, Tn, Tcn, E, start)
    return (P1 - P0)/(e0n*E)
cu, cl = chi(2.5, 0.0), chi(1.5, 0.8)
assert abs(cu*2*an*e0n*0.5 - 1) < 1e-5 and abs(cl*4*an*e0n*0.5 - 1) < 1e-5
ratio = cl/cu
# (3)
C1, T1, C2, T2 = 3.0, 420.0, 2.0, 440.0
Tcx = (C1*T1 - C2*T2)/(C1 - C2)
C480 = C1*(T1 - Tcx)/(480 - Tcx)*1e-9
print(Ps, cu, cl, ratio, Tcx, C480)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{al: 1.3, b: 0.7, T: 1.4, Tc: 2.0, e0: 0.9}, {al: 0.6, b: 1.8, T: 0.5, Tc: 1.2, e0: 1.5}]
V2 = [{al: 1.3, b: 0.7, T: 2.5, Tc: 2.0, e0: 0.9}, {al: 0.6, b: 1.8, T: 3.0, Tc: 1.2, e0: 1.5}]
check(__file__, [('1', 'P_s', lambda s: Pmin(s[al], s[b], s[T], s[Tc], 0.0, 1.0)), ('3', 'T_c', Tcx), ('3', '480Kでの電気容量', C480),
                 ('4', 'ε_r-1', lambda s: (Pmin(s[al], s[b], s[T], s[Tc], 1e-7, 1.0) - Pmin(s[al], s[b], s[T], s[Tc], 0.0, 1.0))/(s[e0]*1e-7)),
                 ('5', '比', ratio)], vals=Vs, tol=1e-4, skip={('2', 'ε_r-1'): 'T>T_c の値の組で下で比べる'})
check(__file__, [('2', 'ε_r-1', lambda s: (Pmin(s[al], s[b], s[T], s[Tc], 1e-7, 0.0) - Pmin(s[al], s[b], s[T], s[Tc], 0.0, 0.0))/(s[e0]*1e-7))],
      vals=V2, tol=1e-4, skip={('1', 'P_s'): '別の組で比較済み', ('3', 'T_c'): '同上', ('3', '480Kでの電気容量'): '同上', ('4', 'ε_r-1'): '同上', ('5', '比'): '同上'})

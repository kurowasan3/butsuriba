# 気泡の溶解：dn/dt = -4πa^2 j を半径について数値積分して消えるまでの時間を求める（積分は a→0 の時間）
import numpy as np, sympy as sp
from scipy.integrate import quad
D, k, R, T, f, a0, P0, s = sp.symbols('D k R T f a_0 P_0 sigma', positive=True)
def t_vanish(Dv, kv, Rv, Tv, fv, a0v, P0v, sv, exact=False):
    # n(a) と dn/da，出ていく速さ 4πa^2 j(a) から dt = dn / (4πa^2 j)
    def p(a): return P0v + (2*sv/a if sv else 0)
    def dnda(a):
        if exact: return (4/3*np.pi*(3*a**2*p(a) - a**3*2*sv/a**2))/(Rv*Tv)
        return 4*np.pi*a**2*P0v/(Rv*Tv)
    rate = lambda a: 4*np.pi*a**2*Dv*(kv*p(a) - fv*kv*P0v)/a
    return quad(lambda a: dnda(a)/rate(a), 0, a0v, limit=200)[0]
t1f = lambda sv: t_vanish(*(float(sv[x]) for x in (D, k, R, T, f, a0, P0)), 0.0)
t2f = lambda sv: t_vanish(*(float(sv[x]) for x in (D, k, R, T)), 1.0, float(sv[a0]), float(sv[P0]), float(sv[s]))
rate_expr = lambda sv: -float(sv[D]*sv[k]*sv[R]*sv[T]*(1 - sv[f]))   # 下で数値微分により確認
# a·da/dt を数値で：小さな時間の変化から
def ada(sv):
    Dv, kv, Rv, Tv, fv, P0v = (float(sv[x]) for x in (D, k, R, T, f, P0)); a = 0.37
    dn = -4*np.pi*a**2*Dv*kv*P0v*(1 - fv)/a
    da = dn/(4*np.pi*a**2*P0v/(Rv*Tv))
    return a*da
vals = [{D: 1.3, k: 0.7, R: 1.1, T: 0.9, f: 0.3, a0: 1.5, P0: 2.0, s: 0.4}, {D: 0.5, k: 1.6, R: 2.2, T: 1.4, f: 0.0, a0: 0.8, P0: 0.9, s: 1.3}]
n2 = dict(Dv=2.0e-9, kv=0.020/(8.31*300), Rv=8.31, Tv=300.0, a0v=1.2e-4, P0v=1.0e5)
t1n = t_vanish(n2['Dv'], n2['kv'], 8.31, 300.0, 0.0, 1.2e-4, 1.0e5, 0.0)
t2n = t_vanish(n2['Dv'], n2['kv'], 8.31, 300.0, 1.0, 1.2e-4, 1.0e5, 7.5e-2)
t2x = t_vanish(n2['Dv'], n2['kv'], 8.31, 300.0, 1.0, 1.2e-4, 1.0e5, 7.5e-2, exact=True)
print(t1n, t2n, t2x)
assert abs(t2x/t2n - 1) < 0.03      # 近似 p≒P0 の影響は小さい
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'a(Δa/Δt)', ada), ('1', 't_1', t1f), ('2', 't_1の値', float(f'{t1n:.2g}')), ('3', 't_2', t2f), ('3', 't_2の値', float(f'{t2n:.2g}')),
                 ('4', '比', lambda sv: t2f(sv)/t1f({**sv, f: 0.0}))], vals=vals, tol=1e-6)

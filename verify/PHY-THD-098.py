# 穴のあるシリンダー：物質量 n を直接追う ODE（dn/dt = -K(P-Pa)/(R T0), V = V0 - q t, P = nRT0/V）を数値積分し，
# 十分時間がたったあとの圧力と手の力を求める．u→0 の傾き b は小さな u での F/u
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
Pa, S, u, K = sp.symbols('P_a S u K', positive=True)
RT = 2.7


def P_end(Pav, Sv, uv, Kv):
    q = Sv*uv
    tau = 1.0/Kv
    V0 = 1.0  # 緩和の度合いは (K-q)/q × ln(V0/V) なので，体積が十分小さくなるまで押す
    Vend = V0*np.exp(-min(40*q/(Kv - q), 25))
    tend = (V0 - Vend)/q
    f = lambda t, y: [-Kv*(y[0]*RT/(V0 - q*t) - Pav)/RT]
    sol = solve_ivp(f, [0, tend], [Pav*V0/RT], rtol=1e-12, atol=1e-14)
    return sol.y[0, -1]*RT/Vend


def P1(sv):
    return P_end(*(float(sv[k]) for k in (Pa, S, u, K)))


F = lambda sv: (P1(sv) - float(sv[Pa]))*float(sv[S])
def b(sv):
    Pav, Sv, Kv = (float(sv[k]) for k in (Pa, S, K)); du = 1e-6*Kv/Sv
    return (P_end(Pav, Sv, du, Kv) - Pav)*Sv/du
vals = [{Pa: 1.3, S: 0.8, u: 0.5, K: 1.1}, {Pa: 0.7, S: 1.6, u: 0.2, K: 0.9}]
for d in vals: d[sp.Symbol('q')] = d[S]*d[u]
num = {Pa: 1.0e5, S: 2.0e-3, u: 0.10, K: 4.0e-4}
P1n, Fn = P1(num), F(num)
# u_c：定常値に落ち着くかどうかの境目を二分法で（q>K では終わりの圧力が初めの体積比以上にふくらむ）
def settles(uv):
    q = num[S]*uv; Kv = num[K]
    V0 = 200*Kv; tend = 0.9*V0/q
    f = lambda t, y: [-Kv*(y[0]*RT/(V0 - q*t) - num[Pa])/RT]
    y = solve_ivp(f, [0, tend], [num[Pa]*V0/RT], rtol=1e-10, atol=1e-14).y[0, -1]*RT/(V0 - q*tend)
    return y < 3*num[Pa]*Kv/max(Kv - q, 1e-30) if q < Kv else False
lo, hi = 0.05, 0.4
for _ in range(40):
    mid = (lo + hi)/2
    lo, hi = (mid, hi) if settles(mid) else (lo, mid)
print(P1n, Fn, lo)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('2', 'P_1', lambda sv: P1(sv)), ('3', 'F', F), ('3', 'b', b)], vals=vals, tol=5e-4,
      skip={('4', 'P_1'): '下で照合', ('4', 'F'): '下で照合', ('4', 'u_c'): '下で照合'})
check(__file__, [('4', 'P_1', P1n), ('4', 'F', Fn), ('4', 'u_c', lo)], vals={}, tol=1e-3,
      skip={('2', 'P_1'): '上で照合', ('3', 'F'): '上で照合', ('3', 'b'): '上で照合'})

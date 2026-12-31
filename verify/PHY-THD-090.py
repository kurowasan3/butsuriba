# ピストンの運動方程式 M dv/dt = (p-P0)S を断熱の式 p V^(5/3)=一定 とともに数値積分し，温度 T での速さ・最大速度を求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
n, R, M, T1, T, P0, m = sp.symbols('n R M T_1 T P_0 m', positive=True)


def run(sv):
    nv, Rv, Mv, T1v, P0v = (float(sv[k]) for k in (n, R, M, T1, P0))
    S = 1.0
    V1 = nv*Rv*T1v/(32*P0v)
    p = lambda V: 32*P0v*(V1/V)**(5/3)
    f = lambda t, y: [S*y[1], (p(y[0]) - P0v)*S/Mv]
    tmax = 50*np.sqrt(Mv*V1/(P0v*S*S))*10
    ev = lambda t, y: y[1]
    sol = solve_ivp(f, [0, tmax], [V1, 0.0], rtol=1e-11, atol=1e-14, dense_output=True, max_step=tmax/20000)
    ts = np.linspace(0, tmax, 400001)
    V, v = sol.sol(ts)
    Tg = p(V)*V/(nv*Rv)
    return ts, V, v, Tg


def v_at(sv):
    ts, V, v, Tg = run(sv)
    Tv = float(sv[T])
    i = np.argmax(Tg < Tv)
    return float(np.interp(Tv, [Tg[i], Tg[i-1]], [v[i], v[i-1]]))


def vmax(sv):
    ts, V, v, Tg = run(sv)
    return v[v.argmax()]


def Tmax(sv):
    ts, V, v, Tg = run(sv)
    return Tg[v.argmax()]


vals = [{n: 1.3, R: 0.9, M: 2.1, T1: 3.0, T: 1.7, P0: 1.1}, {n: 0.7, R: 1.4, M: 0.8, T1: 2.2, T: 0.9, P0: 0.6}]
# (4) 音速との比：c^2 = 5 R T/(3 mu) を最大速度の点で
mu = sp.Symbol('mu')
ratio = lambda sv: vmax(sv)**2/(5*float(sv[R])*Tmax(sv)/(3*float(sv[m])/float(sv[n])))
vals4 = [{**d, m: 0.37} for d in vals]
Mmin = ratio({n: 1.0, R: 8.31, M: 1.0, T1: 300.0, P0: 1e5, m: 4.0e-3})/0.01
print(Mmin)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'p', 32*P0*(T/T1)**sp.Rational(5, 2)), ('2', 'v', v_at), ('3', 'T', Tmax), ('3', 'v_max', vmax),
                 ('4', '比の2乗', ratio)], vals=vals4, tol=2e-4, skip={('4', 'M'): '下で照合'})
check(__file__, [('4', 'M', Mmin)], vals={}, tol=3e-2,
      skip={('1', 'p'): '上で照合', ('2', 'v'): '上で照合', ('3', 'T'): '上で照合', ('3', 'v_max'): '上で照合', ('4', '比の2乗'): '上で照合'})

# 非線形コンデンサー q=βU^3：RC 充電・分配・LC 振動を数値積分で確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
beta, U, E, U0, L, Ub = sp.symbols('beta U E U_0 L U_b', positive=True)
q = beta*U**3
W = sp.integrate(U*sp.diff(q, U), (U, 0, U))
# 充電：β=1, E=1.3, R=1 を数値積分してジュール熱
bn, En, Rn = 1.0, 1.3, 1.0
def Uof(qq): return np.cbrt(qq/bn)
s = solve_ivp(lambda t, y: [(En - Uof(y[0]))/Rn, ((En - Uof(y[0]))/Rn)**2*Rn], [0, 300], [0, 0], rtol=1e-10, atol=1e-12)
Hn = s.y[1, -1]; Hrat = Hn/(bn*En**4)
# 分配：抵抗 1 を通して
U0n = 1.1
s = solve_ivp(lambda t, y: [-(Uof(y[0]) - Uof(y[1]))/1.0, (Uof(y[0]) - Uof(y[1]))/1.0], [0, 300], [bn*U0n**3, 0], rtol=1e-11, atol=1e-13)
U1n = Uof(s.y[0, -1]); Wf = lambda u: 0.75*bn*u**4
loss = 1 - 2*Wf(U1n)/Wf(U0n)
# 小信号の共振：数値で微小振動の周期
Ln, Ubn = 0.7, 1.5
q0 = bn*Ubn**3
def osc(qa, qb, tmax):
    return solve_ivp(lambda t, y: [y[1], -(Uof(y[0]) - Ubn*(1 if qb else 0))/Ln], [0, tmax], [qa, 0], rtol=1e-11, atol=1e-13, dense_output=True, max_step=1e-3)
s = osc(q0*(1 + 1e-4), True, 20)
x = s.y[0] - q0; zc = s.t[np.where(np.diff(np.sign(x)) != 0)[0]]
fnum = 1/(2*np.mean(np.diff(zc)))
fexp = 1/(2*np.pi*Ubn*np.sqrt(3*bn*Ln))
print(fnum, fexp); assert abs(fnum/fexp - 1) < 1e-3
# 大振幅：周期の比
def period(Um):
    s = osc(bn*Um**3, False, 60); zc = s.t[np.where(np.diff(np.sign(s.y[0])) != 0)[0]]
    return 2*np.mean(np.diff(zc))
ratio = period(1.0)/period(0.5)
print(Hrat, U1n/U0n, loss, ratio)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{beta: 1.3, U: 0.7, E: 0.9, U0: 1.7, L: 0.6, Ub: 1.1}, {beta: 0.4, U: 2.1, E: 1.5, U0: 0.3, L: 2.0, Ub: 0.5}]
check(__file__, [('1', 'W', W), ('1', '倍率', W/(q*U/2)), ('2', 'H', Hrat*beta*E**4), ('2', '倍率', Hrat), ('3', 'U_1', U1n/U0n*U0), ('3', '倍率', loss),
                 ('4', 'f', 1/(2*sp.pi*sp.sqrt(L*sp.diff(q, U).subs(U, Ub)))), ('5', '周期', ratio)], vals=Vs, tol=2e-4)

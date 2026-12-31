# 2つの金属球：容量係数の行列から静電エネルギーを計算（D≫a の点電荷近似を行列で表す）して比べる
import sympy as sp
k, e, a, D = sp.symbols('k e a D', positive=True)
# 電位係数 P：φ_A = P_AA Q_A + P_AB Q_B
P = sp.Matrix([[k/a, k/D], [k/D, k/a]])
U = lambda Q: sp.Rational(1, 2)*(Q.T*P*Q)[0]
W1 = U(sp.Matrix([-e, 0]))
dU = sp.simplify(U(sp.Matrix([e, -e])) - U(sp.Matrix([0, 0])))
num = {k*e**2: 2.3e-28}
dUn = float((dU/(k*e**2)).subs({a: 10e-9, D: 100e-9}))*2.3e-28
Tmax = dUn/(10*1.4e-23)
Vth = dU/e
Vthn = dUn/1.6e-19
Tbig = 2.3e-28/(1.0e-2)/(10*1.4e-23)
print(W1, dU, dUn, Tmax, Vthn, Tbig)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{k: 1.3, e: 0.7, a: 0.9, D: 4.1}, {k: 0.6, e: 1.4, a: 0.3, D: 2.0}]
check(__file__, [('1', 'W_1', W1), ('2', 'ΔU', dU), ('3', 'T_max', Tmax), ('4', 'V_th', Vth), ('4', '値', Vthn), ('5', 'T_max', Tbig)], vals=Vs, tol=3e-2)

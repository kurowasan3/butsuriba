# 平行な導体板の表面電荷を「導体内部の電場 0」と「各板の電気量」の連立方程式で解き，力を面ごとに足し合わせる．運動は数値積分
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def faces(charges, eps=1.0, S=1.0):
    """板の電気量のリスト（左から）→ 各板の (左面, 右面) の電荷．面電荷 σ の無限平面の電場 σ/(2ε0) の重ね合わせ"""
    n = len(charges); A = np.zeros((2*n, 2*n)); b = np.zeros(2*n)
    for i in range(n):
        A[i, 2*i] = A[i, 2*i+1] = 1; b[i] = charges[i]
        # 板 i の内部の電場 = (左にある全電荷 − 右にある全電荷)/(2ε0S) = 0
        for k in range(2*n):
            A[n+i, k] = 1 if k <= 2*i else -1
    return np.linalg.solve(A, b).reshape(n, 2)
def field_between(f, i, eps=1.0, S=1.0):          # 板 i と i+1 の間の電場（右向き正）
    return (f[:i+1].sum() - f[i+1:].sum())/(2*eps*S)
Q = 1.0; eps = 1.0; S = 1.0
f = faces([Q, 0.0, -Q])
assert abs(f[1, 0] + Q) < 1e-12
F_B = -f[1, 0]**2/(2*eps*S) + f[1, 1]**2/(2*eps*S)   # 左面は左向き，右面は右向き
assert abs(F_B) < 1e-12
# A と B が接触：1つの導体（電気量 Q）として2枚 → AB の左面と右面
f2 = faces([Q, -Q])
QA, QB = f2[0, 0], f2[0, 1]
assert abs(QA) < 1e-12 and abs(QB - Q) < 1e-12
F = QB**2/(2*eps*S)
# 運動：B の電荷 Q のまま，力はどの位置でも一定か（B と C の2枚で解き直す）
m, L = 2.0, 3.0
def rhs(t, y):
    fb = faces([0.0, Q, -Q])                      # A（電荷 0），B，C
    return [y[1], (fb[1, 1]**2 - fb[1, 0]**2)/(2*eps*S)/m]
hit = lambda t, y: y[0] - L; hit.terminal = True
sol = solve_ivp(rhs, (0, 100), [0, 0], events=hit, rtol=1e-10)
v = sol.y[1, -1]
assert abs(v - Q*np.sqrt(L/(eps*S*m))) < 1e-6
# 静電エネルギー：電場の2乗の体積積分
x = 1.2
fb = faces([0.0, Q, -Q])
U = 0.5*eps*field_between(fb, 0)**2*S*x + 0.5*eps*field_between(fb, 1)**2*S*(L - x)
assert abs(U - Q**2*(L - x)/(2*eps*S)) < 1e-12
ratio = 0.5*m*v**2/(Q**2*L/(2*eps*S))
# C が無い場合
f3 = faces([Q])
QB3 = f3[0, 1]; F3 = QB3**2/(2*eps*S)
Qs, e0, Ss, Ls, ms, xs = sp.symbols('Q ε_0 S L m x', positive=True)
vals = [{Qs: 1.3, e0: 0.7, Ss: 2.0, Ls: 1.5, ms: 0.4, xs: 0.6}, {Qs: 0.5, e0: 1.9, Ss: 0.3, Ls: 2.2, ms: 3.0, xs: 1.1}]
check(__file__, [('1', '電気量', -Qs), ('1', '力', 0), ('2', 'Q_A', 0), ('2', 'Q_B', Qs*QB/Q),
                 ('3', 'F', Qs**2/(2*e0*Ss)*F/(Q**2/2)), ('3', 'v', Qs*sp.sqrt(Ls/(e0*Ss*ms))*v/(Q*np.sqrt(L/m))),
                 ('4', 'U', Qs**2*(Ls - xs)/(2*e0*Ss)), ('4', '倍', ratio), ('5', 'Q_B', Qs*QB3/Q), ('5', '力', Qs**2/(e0*Ss)*F3)], vals=vals, tol=1e-6)

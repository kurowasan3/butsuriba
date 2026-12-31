# 箱の中の RC 回路：節点方程式を数値積分して応答を作り，係数を比べる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
E = 3.0
# X の値（解く）：I(0)=E/r, I(∞)=E/(r+R), τ=rRC/(r+R) を sympy で連立
r, R, C, R1, R2, C2, Es, t = sp.symbols('r R C R_1 R_2 C2 E t', positive=True)
solX = sp.solve([sp.Eq(E/r, 3.0e-3), sp.Eq(E/(r + R), 1.0e-3), sp.Eq(r*R*C/(r + R), 0.30)], [r, R, C], dict=True)[0]
# Y：I(t) = E/R1 + (E/R2) e^{-t/(R2 C2)}
solY = sp.solve([sp.Eq(E/R1, 1.0e-3), sp.Eq(E/R2, 2.0e-3), sp.Eq(R2*C2, 0.30)], [R1, R2, C2], dict=True)[0]
rx, Rx, Cx = [float(solX[s]) for s in (r, R, C)]
R1y, R2y, Cy = [float(solY[s]) for s in (R1, R2, C2)]
# 電圧一定の応答を数値で（X：v の式，Y：枝の電流）
sx = solve_ivp(lambda tt, y: [((E - y[0])/rx - y[0]/Rx)/Cx], [0, 3], [0], dense_output=True, rtol=1e-10, atol=1e-12)
sy = solve_ivp(lambda tt, y: [((E - y[0])/R2y)/Cy], [0, 3], [0], dense_output=True, rtol=1e-10, atol=1e-12)
for tt in [0, 0.1, 0.5, 1.2]:
    Ix = (E - sx.sol(tt)[0])/rx; Iy = E/R1y + (E - sy.sol(tt)[0])/R2y
    Ie = 1.0e-3 + 2.0e-3*np.exp(-tt/0.30)
    assert abs(Ix - Ie) < 1e-8 and abs(Iy - Ie) < 1e-8
# 定電流 1 mA
Is = 1.0e-3
sx2 = solve_ivp(lambda tt, y: [(Is - y[0]/Rx)/Cx], [0, 60], [0], dense_output=True, rtol=1e-11, atol=1e-14)
# Y：C2 の電圧 w, 端子電圧 V：V/R1 + (V-w)/R2 = Is
def Vy(w): return (Is + w/R2y)/(1/R1y + 1/R2y)
sy2 = solve_ivp(lambda tt, y: [((Vy(y[0]) - y[0])/R2y)/Cy], [0, 60], [0], dense_output=True, rtol=1e-11, atol=1e-14)
VX = lambda tt: rx*Is + sx2.sol(tt)[0]; VY = lambda tt: Vy(sy2.sol(tt)[0])
for tt in [0, 0.3, 0.9, 2.0, 10]:
    assert abs(VX(tt) - VY(tt)) < 1e-7
Vi, Vf = VX(0), VX(60)
taup = 0.9 / np.log((Vf - VX(0))/(Vf - VX(0.9)))  # (Vf-V) が e^{-t/τ'}
print(rx, Rx, Cx, R1y, R2y, Cy, Vi, Vf, taup)
# (5) 係数を sympy で：X の微分関係
v = sp.Function('v')(t); I = sp.Function('I')(t)
# V = rI + v, C v' = I - v/R  → a V' + V - b I - c I' = 0 になる a,b,c を求める
a, bb, cc = sp.symbols('a b c')
V = r*I + v
expr = a*sp.diff(V, t) + V - bb*I - cc*sp.diff(I, t)
expr = expr.subs(sp.diff(v, t), (I - v/R)/C)
coef = sp.solve([sp.expand(expr).coeff(f) for f in (v, I, sp.diff(I, t))], [a, bb, cc], dict=True)[0]
# Y の係数が数値で一致
Ya, Yb, Yc = (R1y + R2y)*Cy, R1y, R1y*R2y*Cy
Xa, Xb, Xc = [float(coef[s].subs({r: rx, R: Rx, C: Cx})) for s in (a, bb, cc)]
assert max(abs(Xa - Ya), abs(Xb - Yb), abs(Xc - Yc)) < 1e-6
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Vs = [{Es: 1.3, r: 0.7, R: 0.9, C: 1.7}, {Es: 2.6, r: 1.4, R: 0.3, C: 0.6}]
check(__file__, [('1', '直後の電流', Es/r), ('1', '十分時間後の電流', Es/(r + R)), ('1', 'τ', r*R*C/(r + R)),
                 ('2', 'r', rx/1e3), ('2', 'R', Rx/1e3), ('2', 'C', Cx*1e6), ('3', 'R_1', R1y/1e3), ('3', 'R_2', R2y/1e3), ('3', "C'", Cy*1e6),
                 ('4', 'V_i', Vi), ('4', 'V_f', Vf), ('4', "τ'", taup), ('5', 'a', coef[a]), ('5', 'b', coef[bb]), ('5', 'c', coef[cc])], vals=Vs, tol=1e-5)

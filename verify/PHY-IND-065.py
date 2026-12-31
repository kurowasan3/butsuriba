# PHY-IND-065: コイルとコンデンサーの並列回路．閉じた後と開いた後の回路方程式を数値積分して確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
E, R, L, C = sp.symbols('E R L C', positive=True)
pE, pR, pL, pC = 3.0, 2.0, 0.5, 0.01
# 閉じた後：q はコンデンサー（A 側）の電荷，i はコイル A→B
def closed(t, y):
    q, i = y; vA = q/pC; iR = (pE - vA)/pR
    return [iR - i, vA/pL]
s = solve_ivp(closed, [0, 40], [0, 0], rtol=1e-10, atol=1e-12, dense_output=True)
q, i = s.y[:, -1]
assert abs(i - pE/pR) < 1e-6 and abs(q/pC) < 1e-6
# 直後の電流
y0 = s.sol(1e-9); assert abs((pE - y0[0]/pC)/pR - pE/pR) < 1e-6 and abs(y0[1]) < 1e-6
# 開いた後
def opened(t, y):
    q, i = y; return [-i, q/pC/pL]
o = solve_ivp(opened, [0, 2*np.pi*np.sqrt(pL*pC)], [0, pE/pR], rtol=1e-11, atol=1e-13, dense_output=True)
tt = np.linspace(0, np.pi*np.sqrt(pL*pC), 200001); vA = o.sol(tt)[0]/pC
k = np.argmax(np.abs(vA))
assert vA[k] < 0   # A が低い＝B が高い
sub = {E: pE, R: pR, L: pL, C: pC}
assert abs(tt[k] - float((sp.pi/2*sp.sqrt(L*C)).subs(sub))) < 1e-5
assert abs(-vA[k] - float((E/R*sp.sqrt(L/C)).subs(sub))) < 1e-7
assert abs(max(pE - vA) - float((E + E/R*sp.sqrt(L/C)).subs(sub))) < 1e-7
assert abs(float(((E/R)*sp.sqrt(L/(L/(100*R**2)))).subs(sub)) - 10*pE) < 1e-12

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{E: 3, R: 2, L: .5, C: .01}, {E: 1.3, R: .7, L: 2.2, C: .4}]
check(__file__, [('1', 'I_R', E/R), ('1', 'I_L', 0), ('1', 'I_C', E/R), ('2', 'I_L', E/R), ('2', 'V_C', 0), ('2', 'U', L*E**2/(2*R**2)),
                 ('3', 't_m', sp.pi/2*sp.sqrt(L*C)), ('3', 'V_max', E/R*sp.sqrt(L/C)), ('4', 'C', L/(100*R**2)), ('4', 'V_S', E + E/R*sp.sqrt(L/C))], vals=vals)
print('OK')

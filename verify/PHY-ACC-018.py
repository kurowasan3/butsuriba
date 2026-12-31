# PHY-ACC-018: 途中でコイルを短絡する電気振動．閉じる前後の回路方程式を数値積分し，閉じる時刻を走査して S2 の電流の最大を探す
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
Q0, L, C, Is = sp.symbols('Q_0 L C I_s', positive=True)
pQ, pL, pC = 1.0, 0.5, 0.2
def run(ts, k=3.0):
    # 閉じる前：q' = -i, (1+k)L i' = q/C
    f1 = lambda t, y: [-y[1], y[0]/pC/((1 + k)*pL)]
    if ts > 0:
        a = solve_ivp(f1, [0, ts], [pQ, 0], rtol=1e-11, atol=1e-13); q, i = a.y[:, -1]
    else:
        q, i = pQ, 0.0
    i2 = i   # K2 の電流は一定
    f2 = lambda t, y: [-y[1], y[0]/pC/pL]
    b = solve_ivp(f2, [0, 2*np.pi*np.sqrt(pL*pC)*1.05], [q, i], rtol=1e-11, atol=1e-13, dense_output=True)
    y = b.sol(np.linspace(0, 2*np.pi*np.sqrt(pL*pC)*1.05, 20001))
    return i, np.max(np.abs(y[1] - i2)), np.max(np.abs(y[0]))
T0 = 2*np.pi*np.sqrt(4*pL*pC); Im = pQ/(2*np.sqrt(pL*pC))
sub = {Q0: pQ, L: pL, C: pC}
i, IA, Q1 = run(T0/4)
assert abs(i - Im) < 1e-8 and abs(IA - pQ/np.sqrt(pL*pC)) < 1e-5 and abs(Q1 - pQ/2) < 1e-5
_, IB, _ = run(0.0); assert abs(IB - pQ/np.sqrt(pL*pC)) < 1e-6
best = (0, 0)
for ts in np.linspace(0, T0/4, 121):
    i, Imax, _ = run(ts)
    assert abs(Imax - float((Is + sp.sqrt(Q0**2/(L*C) - 3*Is**2)).subs({**sub, Is: i}))) < 1e-5
    best = max(best, (Imax, i))
assert abs(best[0] - 2*pQ/np.sqrt(3*pL*pC)) < 1e-4 and abs(best[1] - pQ/(2*np.sqrt(3*pL*pC))) < 2e-2
# (5)：k ≤ 1 なら電流最大の瞬間が最大
Tk = lambda k: 2*np.pi*np.sqrt((1 + k)*pL*pC)
for k, ok in ((0.5, True), (0.9, True), (2.0, False)):
    vals_ = [run(ts, k)[1] for ts in np.linspace(0, Tk(k)/4, 41)]
    assert (max(vals_) <= vals_[-1] + 1e-6) == ok
for k in (2.0, 4.0):
    a2 = run(Tk(k)/4, k)[1]; a3 = run(0.0, k)[1]
    assert (a2 > a3) == (k < 3)

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{Q0: 1, L: .5, C: .2, Is: .7}, {Q0: 2.3, L: 1.7, C: .3, Is: .4}]
check(__file__, [('1', 'T_0', 4*sp.pi*sp.sqrt(L*C)), ('1', 'I_m', Q0/(2*sp.sqrt(L*C))), ('2', 'Q_1', Q0/2), ('2', 'I_A', Q0/sp.sqrt(L*C)),
                 ('3', 'I_B', Q0/sp.sqrt(L*C)), ('4', 'I_max', Is + sp.sqrt(Q0**2/(L*C) - 3*Is**2)), ('4', 'I_s', Q0/(2*sp.sqrt(3*L*C))),
                 ('4', '最大の値', 2*Q0/sp.sqrt(3*L*C))], vals=vals)
print('OK')

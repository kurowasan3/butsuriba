# ネオンランプの点滅：充電を微分方程式で数値積分し，点灯（V_on）・消灯（V_off）を事象として扱って周期・エネルギーを直接測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def blink(E, Von, Voff, R, C, n=6, rN=None):
    """rN を与えると，点灯中のランプを抵抗 rN とみなして放電も積分する（点灯時間が短い極限の確認）"""
    V, t, times, WE, WN, WR = 0.0, 0.0, [], 0.0, 0.0, 0.0
    for _ in range(n):
        ev = lambda t, y: y[0] - Von; ev.terminal = True; ev.direction = 1
        f = lambda t, y: [(E - y[0])/(R*C), E*(E - y[0])/R, (E - y[0])**2/R]
        s = solve_ivp(f, (t, t + 100*R*C), [V, 0, 0], events=ev, rtol=1e-12, atol=1e-14)
        t = s.t[-1]; V = Von; WE += s.y[1, -1]; WR += s.y[2, -1]; times.append(t)
        if rN is None:
            WN += 0.5*C*(Von**2 - Voff**2); V = Voff
        else:
            ev2 = lambda t, y: y[0] - Voff; ev2.terminal = True; ev2.direction = -1
            g = lambda t, y: [((E - y[0])/R - y[0]/rN)/C, y[0]**2/rN, E*(E - y[0])/R, (E - y[0])**2/R]
            s = solve_ivp(g, (t, t + 100*R*C), [Von, 0, 0, 0], events=ev2, rtol=1e-12, atol=1e-16)
            t = s.t[-1]; V = Voff; WN += s.y[1, -1]; WE += s.y[2, -1]; WR += s.y[3, -1]
    return np.array(times), WE, WN, WR
E_, Von, Voff, R, C = 150.0, 100.0, 50.0, 5.0e5, 2.0e-6
tm, WE, WN, WR = blink(E_, Von, Voff, R, C)
T = np.diff(tm)
assert np.allclose(T, R*C*np.log((E_ - Voff)/(E_ - Von)), rtol=1e-8)
assert abs(tm[0] - R*C*np.log(E_/(E_ - Von))) < 1e-8
# 1周期あたり（最初の充電を除く）：6回の点灯のうち2〜6回目の充電5回分を比べるため，n を変えた差をとる
tm2, WE2, WN2, WR2 = blink(E_, Von, Voff, R, C, n=7)
dWE, dWN, dWR = WE2 - WE, WN2 - WN, WR2 - WR
assert abs(dWE - E_*C*(Von - Voff)) < 1e-9 and abs(dWN - 0.5*C*(Von**2 - Voff**2)) < 1e-12
ratio = dWN/dWE
# (5)(i) R を変えても割合は同じ
for R2 in [1e4, 3e6]:
    _, a, b, _ = blink(E_, Von, Voff, R2, C, n=6); _, a2, b2, _ = blink(E_, Von, Voff, R2, C, n=7)
    assert abs((b2 - b)/(a2 - a) - ratio) < 1e-9
# 点灯時間が短い極限（ランプの抵抗が小さい）でも同じになること
_, a, b, _ = blink(E_, Von, Voff, R, C, n=3, rN=1.0); _, a2, b2, _ = blink(E_, Von, Voff, R, C, n=4, rN=1.0)
assert abs((b2 - b) - 0.5*C*(Von**2 - Voff**2)) < 1e-4*0.5*C*(Von**2 - Voff**2)
# (5)(ii) 点灯中の電圧 V_off で，C の放電が終わった後に N を流れる電流は (E - V_off)/R
Im = 1.0e-4
Rc = (E_ - Voff)/Im
for R2, lit in [(0.5*Rc, True), (2*Rc, False)]:
    assert ((E_ - Voff)/R2 >= Im) == lit
Es, Vo, Vf, Rs, Cs = sp.symbols('E V_on V_off R C', positive=True)
t = sp.symbols('t', positive=True)
Vt = lambda Va: Es - (Es - Va)*sp.exp(-t/(Rs*Cs))
t1 = sp.solve(sp.Eq(Vt(0), Vo), t)[0]; Ts = sp.solve(sp.Eq(Vt(Vf), Vo), t)[0]
vals = [{Es: 3.0, Vo: 2.1, Vf: 0.8, Rs: 1.3, Cs: 0.7}, {Es: 5.2, Vo: 1.9, Vf: 1.1, Rs: 0.6, Cs: 2.4}]
check(__file__, [('1', 't_1', t1), ('2', 'T', Ts), ('3', '電気量', Cs*(Vo - Vf)),
                 ('3', 'W_N', sp.Rational(1, 2)*Cs*Vo**2 - sp.Rational(1, 2)*Cs*Vf**2), ('3', 'W_E', Es*Cs*(Vo - Vf)),
                 ('4', 'T', R*C*0.69), ('4', 'W_N', dWN), ('4', '割合', ratio)], vals=vals, tol=1e-3)

# PHY-OSC-098 : 空気ばねつき U 字管（断熱の圧力をそのまま使って小振幅で数値積分し，周期を測る）
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
l, g, h0, L, gam = sp.symbols('l g h_0 L gamma', positive=True)
def period(lv, gv, h0v, Lv, gv_, left=False, right=True, amp=1e-5):
    rho = 1.0; p0 = rho*gv*h0v   # 単位断面積あたり
    def f(t, s):
        x = s[0]
        F = -2*rho*gv*x
        if right: F -= p0*((Lv/(Lv - x))**gv_ - 1)
        if left:  F += p0*((Lv/(Lv + x))**gv_ - 1)
        return [s[1], F/(rho*lv)]
    ev = lambda t, s: s[1]; ev.direction = 1
    r = solve_ivp(f, [0, 20], [-amp, 0], events=ev, rtol=1e-12, atol=1e-16, max_step=1e-3)
    return r.t_events[0][1] - r.t_events[0][0]
T0 = period(0.43, 9.8, 0.75, 0.375, 1.4, right=False)
assert abs(T0 - 2*np.pi*np.sqrt(0.43/19.6)) < 1e-6
# (3) 測定値に合う γ を数値で探す（周期の比 0.93/0.60 を再現）
ratio = 0.93/0.60
gfit = brentq(lambda gg: T0/period(0.43, 9.8, 0.75, 0.375, gg) - ratio, 1.0, 2.0, xtol=1e-10)
print('gamma', gfit)
T2n = period(0.43, 9.8, 0.75, 0.375, gfit, left=True, right=True)*0.93/T0   # 測定 T0=0.93 に合わせた尺度
T1iso = period(0.43, 9.8, 0.75, 0.375, 1.0)*0.93/T0
print(T2n, T1iso)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{l: 0.43, g: 9.8, h0: 0.75, L: 0.375, gam: 1.4}, {l: 0.8, g: 9.8, h0: 0.75, L: 0.2, gam: 1.67}]
check(__file__, [('1', 'T_0', lambda s: period(s[l], s[g], s[h0], s[L], s[gam], right=False)),
                 ('2', 'T_1', lambda s: period(s[l], s[g], s[h0], s[L], s[gam])),
                 ('3', 'γ', gfit), ('4', 'T_2', T2n), ('5', "T_1'", T1iso)], vals=vals, tol=1e-2)

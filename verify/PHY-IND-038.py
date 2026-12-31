# PHY-IND-038: 回転する可変コンデンサー＋ソレノイド＋小さなコイル．時間の数値微分・数値積分で確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp, quad
e0, a, w, V, d, mu0, n, s, r, C0, tau, Lc = sp.symbols('epsilon_0 a omega V d mu_0 n s r C_0 tau L_c', positive=True)
P = dict(e0=8.85e-12, a=0.05, w=30.0, V=200.0, d=1e-3, mu0=4e-7*np.pi, n=3000.0, s=2e-4, r=0.5)
def Cnum(t):
    ph = (P['w']*t) % (2*np.pi); ph = ph if ph <= np.pi else 2*np.pi - ph
    return P['e0']*P['a']**2*ph/(2*P['d'])
T = np.pi/P['w']; h = 1e-7
I_num = P['V']*(Cnum(0.3*T + h) - Cnum(0.3*T - h))/(2*h)
I0 = e0*a**2*w*V/(2*d)
sub = {e0: P['e0'], a: P['a'], w: P['w'], V: P['V'], d: P['d'], mu0: P['mu0'], n: P['n'], s: P['s'], r: P['r']}
assert abs(I_num/float(I0.subs(sub)) - 1) < 1e-6
# (2) 電荷一定での仮想仕事からモーメント：-dU/dφ|_Q
phi, Q = sp.symbols('phi Q', positive=True)
Cphi = e0*a**2*phi/(2*d)
torque = sp.simplify((-sp.diff(Q**2/(2*Cphi), phi)).subs(Q, Cphi*V))
M = torque                                         # 重なりを増やす向きの大きさ → 外部は逆向きに加える
Wb = V*(Cphi.subs(phi, sp.pi) - 0)*V
assert sp.simplify(Wb - sp.Rational(1, 2)*Cphi.subs(phi, sp.pi)*V**2 - M*sp.pi) == 0   # 電池の仕事 = 静電エネルギー + 外部が受け取る仕事
# (3) 入れかわりを有限時間 τ の直線変化にして小コイルの電流を積分
q3 = 2*mu0*n*s*I0/r
taun = 1e-4
def Isol(t):  # τ の間に +I0 → -I0
    I0n = float(I0.subs(sub)); return I0n if t < 0 else (-I0n if t > taun else I0n*(1 - 2*t/taun))
dPhidt = lambda t: P['mu0']*P['n']*P['s']*(Isol(t + 1e-9) - Isol(t - 1e-9))/2e-9
qn = quad(lambda t: abs(dPhidt(t))/P['r'], 0, taun, limit=200)[0]
assert abs(qn/float(q3.subs(sub)) - 1) < 1e-4
# (4) C = C0(1-cos ωt)/2 の小コイル電流の振幅（数値）
C0n = 1e-9
tt = np.linspace(0, 2*np.pi/P['w'], 20001)
I4 = P['V']*np.gradient(C0n*(1 - np.cos(P['w']*tt))/2, tt)
i4 = P['mu0']*P['n']*P['s']*np.gradient(I4, tt)/P['r']
im = mu0*n*s*C0*V*w**2/(2*r)
assert abs(np.max(np.abs(i4[5:-5]))/float(im.subs(sub).subs(C0, C0n)) - 1) < 1e-4
# (5) 自己インダクタンス L_c を入れた小コイル：L di/dt + r i = -dΦ/dt を数値積分
dPhi = 2*mu0*n*s*I0
Jf = dPhi**2/(r*tau); J0 = dPhi**2/(2*Lc)
Lcn = 1e-3; dPn = float(dPhi.subs(sub)); taun2 = 1e-3*Lcn/P['r']
def rhs(t, y):
    i, Jh, qq = y
    emf = dPn/taun2 if 0 <= t <= taun2 else 0.0
    di = (emf - P['r']*i)/Lcn
    return [di, P['r']*i*i, i]
so = solve_ivp(rhs, [0, 40*Lcn/P['r']], [0, 0, 0], max_step=taun2/20, rtol=1e-9, atol=1e-15, method='LSODA')
assert abs(so.y[1, -1]/float(J0.subs(sub).subs(Lc, Lcn)) - 1) < 5e-3
assert abs(so.y[2, -1]/float(q3.subs(sub)) - 1) < 1e-4

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{e0: .7, a: 1.3, w: 2.1, V: 3.3, d: .4, mu0: 1.7, n: 2.0, s: .6, r: .9, C0: 1.4, tau: .3, Lc: .8},
        {e0: 1.9, a: .45, w: 5.1, V: .8, d: 1.3, mu0: .35, n: 7.0, s: 2.2, r: 3.1, C0: .23, tau: 1.7, Lc: .17}]
check(__file__, [('1', 'I_0', I0), ('1', 'B_0', mu0*n*I0), ('1', '小さなコイルの電流', 0), ('2', 'M', M), ('2', 'W', Wb),
                 ('3', 'q', q3), ('4', 'i_m', im), ('5', 'J', Jf), ('5', 'J_0', J0)], vals=vals)
print('OK')

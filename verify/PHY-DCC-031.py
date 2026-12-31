# PHY-DCC-031 検算：ダイオードの導通を毎刻判定しながら回路を数値積分し，時刻・時定数・熱・電池Bのエネルギーを直接求める
import sys, pathlib, math
import numpy as np, sympy as sp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(E, R, r, C, closed, V0, T, dt):
    """P の電位 V を追う。D の電流 iD = max(0,(V-E/2)/r)。熱と電池 B へのエネルギーも積算"""
    V, t = V0, 0.0; Q = U = 0.0; t_on = None; hist = []
    while t < T:
        iS = (E - V)/R if closed else 0.0
        iD = max(0.0, (V - E/2)/r)
        if iD > 0 and t_on is None: t_on = t
        Q += iD*iD*r*dt; U += E/2*iD*dt
        V += (iS - iD)/C*dt; t += dt; hist.append((t, V))
    return V, Q, U, t_on, np.array(hist)

E, R, C = 1.0, 1.0, 1.0
dt = 2e-5
Vf, _, _, t1, h = run(E, R, R, C, True, 0.0, 12.0, dt)
I0 = (E - 0.0)/R
# t > t1 の時定数：V_f - V が 1/e になる時間
k = np.searchsorted(h[:, 0], t1); d0 = Vf - h[k, 1]
k2 = np.argmax(Vf - h[:, 1] < d0/math.e); tau2 = h[k2, 0] - h[k, 0]
ID = (Vf - E/2)/R
V1, Q, U, _, _ = run(E, R, R, C, False, Vf, 30.0, dt)
# (4) r = 0.37
r = 0.37
Vf4, _, _, _, _ = run(E, R, r, C, True, 0.0, 15.0, dt)
_, Q4, _, _, _ = run(E, R, r, C, False, Vf4, 15.0, dt)
print('t1', t1, 'tau2', tau2, 'Vf', Vf, 'ID', ID, 'V1', V1, 'Q', Q, 'U', U, 'Vf4', Vf4, 'Q4', Q4)
Es, Rs, Cs, rs = sp.symbols('E R C r', positive=True)
check(__file__, [('1', 'I_0', I0), ('1', 't_1', t1), ('1', 't_1の値', 2.0e4*50e-6*t1/(R*C)), ('2', "τ'", tau2), ('2', 'V_f', Vf), ('2', 'I_D', ID),
                 ('3', 'V_1', V1), ('3', 'Q', Q), ('3', 'U', U), ('4', "V_f'", Vf4), ('4', "Q'", Q4)],
      vals={Es: E, Rs: R, Cs: C, rs: r}, tol=5e-3)

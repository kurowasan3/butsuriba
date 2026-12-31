# PHY-IND-061: 角形ヒステリシスのコイル．規則どおりに小さな時間刻みで回路を進め，時刻・電圧・鉄心に入るエネルギーを数える
import numpy as np, sympy as sp
L, Lam, Ic, R, E = sp.symbols('L Λ I_c R E', positive=True)
pL, pLam, pIc, pR, pE = 0.5, 0.8, 1.0, 2.0, 5.0
dt = 2e-6
def run(I, s, emf, tmax, stop=None):
    t = 0.0; Wc = 0.0; ts = None; te = None; Vs = None
    while t < tmax:
        # 磁化が変化できるか
        if (I >= pIc and s < 1 and emf - pR*I > 0) or (I <= -pIc and s > -1 and emf - pR*I < 0):
            I = pIc if I > 0 else -pIc
            V = emf - pR*I
            if ts is None: ts = t
            Vs = V
            s += V/pLam*dt; Wc += V*I*dt
            if s >= 1 or s <= -1:
                s = max(-1, min(1, s)); te = t
                if stop == 'flip': return ts, te, Vs, Wc, I, s
        else:
            I += (emf - pR*I)/pL*dt
        t += dt
    return ts, te, Vs, Wc, I, s
ts, te, Vs, Wc, I, s = run(0.0, -1.0, pE, 10, 'flip')
sub = {L: pL, Lam: pLam, Ic: pIc, R: pR, E: pE}
t1 = L/R*sp.log(E/(E - R*Ic)); Ts = 2*Lam/(E - R*Ic)
assert abs(ts - float(t1.subs(sub))) < 1e-4 and abs((te - ts) - float(Ts.subs(sub))) < 1e-4
assert abs(Vs - (pE - pR*pIc)) < 1e-9 and abs(Wc - 2*pLam*pIc) < 1e-4
# 十分時間後に向きを逆に
I = pE/pR; s = 1.0
assert abs((-pE - pR*I) - (-2*pE)) < 1e-12
ts2, te2, Vs2, Wc2, I2, s2 = run(I, s, -pE, 10, 'flip')
assert abs(ts2 - float((L/R*sp.log(2*E/(E - R*Ic))).subs(sub))) < 1e-4
assert abs(Wc + Wc2 - 4*pLam*pIc) < 2e-4
# E, R を変えても1往復の損失は同じ
pE, pR = 9.0, 1.3
a = run(0.0, -1.0, pE, 10, 'flip'); b = run(pE/pR, 1.0, -pE, 10, 'flip')
assert abs(a[3] + b[3] - 4*pLam*pIc) < 2e-4

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{L: .5, Lam: .8, Ic: 1, R: 2, E: 5}, {L: 1.3, Lam: .3, Ic: .4, R: 3.3, E: 2.1}]
check(__file__, [('1', 't_1', t1), ('2', 'V_s', E - R*Ic), ('2', 'T_s', Ts), ('3', 'W_s', 2*Lam*Ic), ('4', "V'", 2*E),
                 ('4', 't_2', L/R*sp.log(2*E/(E - R*Ic))), ('5', 'W', 4*Lam*Ic)], vals=vals)
print('OK')

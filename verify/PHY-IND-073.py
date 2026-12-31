# PHY-IND-073: 同軸ケーブル．C', L' は電場・磁場の数値積分で，波は LC のはしご回路（N 区画）を時間刻みで解いて確かめる
import numpy as np, sympy as sp
from scipy.integrate import quad
e0, m0, a, b, E, r, Z, l = sp.symbols('epsilon_0 mu_0 a b E r Z l', positive=True)
pe, pm, pa, pb = 1.0, 1.0, 0.2, 0.9     # 単位をそろえた数値で
Cp = 1/quad(lambda x: 1/(2*np.pi*pe*x), pa, pb)[0]
Lp = quad(lambda x: pm/(2*np.pi*x), pa, pb)[0]
sub = {e0: pe, m0: pm, a: pa, b: pb}
assert abs(Cp - float((2*sp.pi*e0/sp.log(b/a)).subs(sub))) < 1e-10 and abs(Lp - float((m0*sp.log(b/a)/(2*sp.pi)).subs(sub))) < 1e-10
Zc = np.sqrt(Lp/Cp); uu = 1/np.sqrt(Lp*Cp)
assert abs(uu - 1/np.sqrt(pe*pm)) < 1e-12
assert abs(float((sp.sqrt(m0/e0)*sp.log(b/a)/(2*sp.pi)).subs({m0: 1, e0: 1, a: 1, b: sp.exp(sp.Rational(5, 4))}))*120*sp.pi - 75) < 1e-9
def ladder(rr, pE=1.0, ll=1.0, N=400, T=None, dtf=0.5):
    dx = ll/N; Lc, Cc = Lp*dx, Cp*dx
    dt = dtf*np.sqrt(Lc*Cc)
    V = np.zeros(N); I = np.zeros(N)       # I[k]: 区画 k のコイルの電流（左から右），V[k]: 区画 k のコンデンサー
    heat = 0.0; out = []; t = 0.0
    T = T or 60*ll/uu
    while t < T:
        # 電池の電流 Is は I[0]（最初のコイルを電池から流れる）
        Vin = V[:-1]
        I[0] += dt/Lc*(pE - rr*I[0] - V[0])
        I[1:] += dt/Lc*(V[:-1] - V[1:])
        heat += rr*I[0]**2*dt
        dV = np.empty(N); dV[:-1] = I[:-1] - I[1:]; dV[-1] = I[-1]
        V += dt/Cc*dV
        t += dt; out.append((t, V[0], V[N//2], I[0]))
    return np.array(out), V, I, heat
o, V, I, heat = ladder(Zc)
# 波面が着く前の左端の電圧・電流
k = np.searchsorted(o[:, 0], 0.5/uu)
assert abs(o[k, 1] - 0.5) < 0.02 and abs(o[k, 3] - 0.5/Zc) < 0.02/Zc
# 2l/u を過ぎると左端は E，その後中央も E のまま
k2 = np.searchsorted(o[:, 0], 2.2/uu); assert abs(o[k2, 1] - 1) < 0.03 and abs(o[k2, 2] - 1) < 0.03
k1 = np.searchsorted(o[:, 0], 1.8/uu); assert abs(o[k1, 1] - 0.5) < 0.03
assert abs(heat - 0.5*Cp*1.0) < 0.01*0.5*Cp
# r ≠ Z でも熱は C' l E^2 / 2（最後まで十分待つ）
for rr in (0.3*Zc, 3*Zc):
    _, V, I, h = ladder(rr, T=400/uu, N=200)
    assert abs(V.mean() - 1) < 0.01 and abs(h - 0.5*Cp) < 0.02*0.5*Cp

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{e0: 1.3, m0: .7, a: .2, b: .9, E: 2, r: 3, Z: 1.7, l: 2.5}, {e0: .3, m0: 2.1, a: 1.2, b: 4.9, E: .2, r: .3, Z: 7.7, l: .5}]
check(__file__, [('1', "C'", 2*sp.pi*e0/sp.log(b/a)), ('1', "L'", m0*sp.log(b/a)/(2*sp.pi)), ('2', 'u', 1/sp.sqrt(e0*m0)),
                 ('2', 'Z', sp.sqrt(m0/e0)*sp.log(b/a)/(2*sp.pi)), ('2', '値', 75), ('3', 'V_1', Z*E/(Z + r)), ('3', 'I_1', E/(Z + r)), ('3', '比', 1),
                 ('4', '時刻', 2*l*sp.sqrt(e0*m0)), ('4', '電圧', E), ('5', '熱', sp.pi*e0*l*E**2/sp.log(b/a))], vals=vals)
print('OK')

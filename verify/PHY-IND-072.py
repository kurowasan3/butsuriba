# PHY-IND-072: 動く磁気単極子．円を貫く磁束は B の面積分，電場は「動く単極子の電場」E = Φm v×(r̂)/(4π r²) の式で別に計算して比べる
import numpy as np, sympy as sp
from scipy.integrate import quad
Pm, v, b, t, q, h, e = sp.symbols('Phi_m v b t q h e', positive=True)
pP, pv, pb = 1.7, 2.0, 0.6
def flux(tt):   # t<0：単極子は z=v t
    zm = pv*tt
    return quad(lambda r: pP/(4*np.pi)*(-zm)/(r*r + zm*zm)**1.5*2*np.pi*r, 0, pb)[0]
for tt in (-0.05, -0.3, -2.0):
    assert abs(flux(tt) - float((Pm/2*(1 + v*t/sp.sqrt(v**2*t**2 + b**2))).subs({Pm: pP, v: pv, b: pb, t: tt}))) < 1e-10
def Efield(tt):
    r = np.array([pb, 0, -pv*tt]); vv = np.array([0, 0, pv])
    return pP/(4*np.pi)*np.cross(vv, r)/np.linalg.norm(r)**3
Ef = Pm*v*b/(4*sp.pi*(v**2*t**2 + b**2)**sp.Rational(3, 2))
for tt in (-0.4, 0.0, 0.7):
    assert abs(np.linalg.norm(Efield(tt)) - float(Ef.subs({Pm: pP, v: pv, b: pb, t: tt}))) < 1e-12
# 向き：P=(b,0,0) で y 成分の符号．上から見て時計回り＝ P で -y 向き．上の式は向きを除いた大きさの照合．ファラデーの法則で向きを決める
dPhi = (flux(-0.3 + 1e-6) - flux(-0.3 - 1e-6))/2e-6
assert dPhi > 0      # 正の向きに増える → 反時計回りの周回積分は負 → 時計回り
imp = quad(lambda tt: np.linalg.norm(Efield(tt)), -np.inf, np.inf)[0]
assert abs(imp - pP/(2*np.pi*pb)) < 1e-9
tt = sp.Symbol('tt', real=True)
assert sp.simplify(sp.integrate(1/(v**2*tt**2 + b**2)**sp.Rational(3, 2), (tt, -sp.oo, sp.oo)) - 2/(v*b**2)) == 0
Phimin = 6.6e-34/1.6e-19
assert abs(Phimin/4.1e-15 - 1) < 0.01

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{Pm: 1.7, v: 2, b: .6, t: -.3, q: 1.3}, {Pm: .4, v: .3, b: 1.9, t: -2.3, q: .2}]
check(__file__, [('1', 'Φ', Pm/2*(1 + v*t/sp.sqrt(v**2*t**2 + b**2))), ('2', 'E', Ef), ('2', 'E_max', Pm*v/(4*sp.pi*b**2)),
                 ('3', 'p', q*Pm/(2*sp.pi*b)), ('4', 'L', q*Pm/(2*sp.pi)), ('4', 'Φ_min', float(f'{Phimin:.2g}'))], vals=vals)
print('OK')

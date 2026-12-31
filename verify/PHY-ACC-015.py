# PHY-ACC-015: ウィーン形ブリッジ．複素インピーダンスを数値で計算し，ω を細かく走査して位相・最小値・半値の点を探す
import numpy as np, sympy as sp
from scipy.optimize import brentq, minimize_scalar
R, C, V0, x = sp.symbols('R C V_0 x', positive=True)
pR, pC = 5.0e3, 20e-9
def H(w, Rv=pR, Cv=pC):
    Zs = Rv + 1/(1j*w*Cv); Zp = 1/(1/(2*Rv) + 1j*w*Cv/2)
    return Zp/(Zs + Zp)
w0n = brentq(lambda w: np.angle(H(w)), 1e2, 1e6)
assert abs(w0n - 1/(pR*pC)) < 1e-6*w0n and abs(H(w0n) - 0.5) < 1e-12
f0 = w0n/(2*3.14); assert abs(f0/1.6e3 - 1) < 0.01
w0 = 1/(pR*pC)
for xx in (1.3, 2.0, 7.0):
    got = abs(H(xx*w0) - 0.5)
    want = (xx - 1/xx)/(2*np.sqrt(16 + (xx - 1/xx)**2))
    assert abs(got - want) < 1e-12
g = lambda w: abs(H(w) - 0.5) - 1/(2*np.sqrt(2))
wp = brentq(g, w0*1.01, w0*100); wm = brentq(g, w0/100, w0*0.99)
assert abs(wp*pR*pC - (np.sqrt(5) + 2)) < 1e-8 and abs(wm*pR*pC - (np.sqrt(5) - 2)) < 1e-8
res = minimize_scalar(lambda lw: abs(H(np.exp(lw)) - 9/20), bounds=(np.log(w0/50), np.log(w0*50)), method='bounded', options={'xatol': 1e-10})
assert abs(res.fun - 1/20) < 1e-9 and abs(np.exp(res.x)/w0 - 1) < 1e-4
# 円の確認
for w in np.geomspace(w0/100, w0*100, 50): assert abs(abs(H(w) - 0.25) - 0.25) < 1e-12

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{R: 5e3, C: 2e-8, V0: 1.3, x: 1.7}, {R: 1.3, C: .7, V0: .4, x: 3.1}]
check(__file__, [('1', 'ω_0', 1/(R*C)), ('1', '比', sp.Rational(1, 2)), ('2', 'f_0', float(f'{f0:.2g}')),
                 ('3', 'V_out', V0*(x - 1/x)/(2*sp.sqrt(16 + (x - 1/x)**2))), ('4', 'ω_+', (sp.sqrt(5) + 2)/(R*C)), ('4', 'ω_-', (sp.sqrt(5) - 2)/(R*C)),
                 ('5', '最小値', V0/20), ('5', '角周波数', 1/(R*C))], vals=vals)
print('OK')

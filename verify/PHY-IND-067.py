# PHY-IND-067: 回転する棒．棒の各部分の vB を数値で足して起電力を出し，1回転の熱を時間刻みで足す
import numpy as np, sympy as sp
from scipy.integrate import quad
B, Bp, a, b, k, w, R, Phi, al = sp.symbols("B B' a b k omega R Phi alpha", positive=True)
pa, pb, pw, pR = 0.8, 0.3, 5.0, 2.0
emf = lambda Bfun: quad(lambda r: Bfun(r)*pw*r, 0, pa, points=[pb])[0]
flux = lambda Bfun: quad(lambda r: Bfun(r)*2*np.pi*r, 0, pa, points=[pb])[0]
for Bfun in (lambda r: 1.3, lambda r: 0.7*(r > pb), lambda r: 2.0*r, lambda r: np.exp(-r)*r**2):
    assert abs(emf(Bfun) - pw*flux(Bfun)/(2*np.pi)) < 1e-10
assert abs(emf(lambda r: 1.3) - 0.5*1.3*pw*pa**2) < 1e-12
assert abs(emf(lambda r: 0.7*(r > pb)) - 0.5*0.7*pw*(pa**2 - pb**2)) < 1e-10
assert abs(emf(lambda r: 2.0*r) - 2.0*pw*pa**3/3) < 1e-12
# 力のモーメント（電磁力）×ω = 熱
V = 0.5*1.3*pw*pa**2; I = V/pR; N = quad(lambda r: I*1.3*r, 0, pa)[0]
assert abs(N - float((B**2*w*a**4/(4*R)).subs({B: 1.3, w: pw, a: pa, R: pR}))) < 1e-12
# 扇形：1回転を時間刻みで
pPhi, pal = 0.9, 1.1
Ba = 2*pPhi/(pal*pa**2)
th = (np.arange(400000) + .5)/400000*2*np.pi
Vt = np.where(th < pal, 0.5*Ba*pw*pa**2, 0.0)
Pbar = np.mean(Vt**2/pR)
assert abs(Pbar - float((w**2*Phi**2/(2*sp.pi*al*R)).subs({w: pw, Phi: pPhi, al: pal, R: pR}))) < 1e-5*Pbar
assert abs(np.mean(Vt) - pw*pPhi/(2*np.pi)) < 1e-5
ratio = Pbar/((pw*pPhi/(2*np.pi))**2/pR)
assert abs(ratio - 2*np.pi/pal) < 1e-4

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{B: 1.3, Bp: .7, a: .8, b: .3, k: 2, w: 5, R: 2, Phi: .9, al: 1.1}, {B: .3, Bp: 1.7, a: 1.8, b: 1.3, k: .2, w: .5, R: 3, Phi: 2.9, al: 4.1}]
check(__file__, [('1', 'V_1', B*w*a**2/2), ('1', 'N_1', B**2*w*a**4/(4*R)), ('2', 'V_2', Bp*w*(a**2 - b**2)/2), ('3', 'V_3', k*w*a**3/3),
                 ('4', '平均の仕事率', w**2*Phi**2/(2*sp.pi*al*R)), ('5', '倍率', 2*sp.pi/al)], vals=vals)
print('OK')

# コンプトン散乱：(1) は非相対論の保存則を数値で解いて近似式と比べる．(2)〜(5) は (1) の式（相対論でも厳密に成り立つ）を前提に，
# 相対論の運動量・エネルギー保存則を数値で解いて E'，K，θ，K の最大を求める
import numpy as np, sympy as sp
from scipy.optimize import brentq, minimize_scalar
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
h, m, c = 1.0, 1.0, 1.0
# (1) 非相対論：λ' を未知数として，K = p_e^2/2m とエネルギー保存を解く
for lam, phi in [(300.0, 1.1), (500.0, 2.7)]:
    f = lambda lp: (h*c/lam - h*c/lp) - ((h/lam)**2 + (h/lp)**2 - 2*h*h*np.cos(phi)/(lam*lp))/(2*m)
    lp = brentq(f, lam*(1 + 1e-12), lam*1.1)
    assert abs((lp - lam)/(h*(1 - np.cos(phi))/(m*c)) - 1) < 1e-2, (lp - lam)
# 相対論の厳密解（電子のエネルギー sqrt((pc)^2+(mc^2)^2)）
def scatter(E, phi):
    g = lambda Ep: (E - Ep + m*c*c) - np.sqrt((E/c)**2 + (Ep/c)**2 - 2*E*Ep*np.cos(phi)/c**2)*0 - np.sqrt(((E/c)**2 + (Ep/c)**2 - 2*E*Ep*np.cos(phi)/c**2)*c*c + (m*c*c)**2)
    Ep = brentq(g, 1e-9*E, E)
    px, py = E/c - Ep/c*np.cos(phi), -Ep/c*np.sin(phi)
    return Ep, E - Ep, np.arctan2(-py, px)
for E, phi in [(0.1, 1.3), (0.37, 2.2), (0.1, np.pi)]:
    Ep, K, th = scatter(E, phi)
    assert abs(Ep - E/(1 + E*(1 - np.cos(phi))/(m*c*c))) < 1e-12
Ep4, K4, _ = scatter(51.1/511, np.pi)
Ep4 *= 511; K4 *= 511
_, _, th90 = scatter(0.23, np.pi/2); assert abs(np.tan(th90) - 1/(1 + 0.23)) < 1e-12
res = minimize_scalar(lambda p: -scatter(0.42, p)[1], bounds=(0.01, np.pi), method='bounded', options={'xatol': 1e-10})
assert abs(res.x - np.pi) < 1e-3 and abs(-res.fun - 2*0.42**2/(1 + 2*0.42)) < 1e-9
# (5)(ii) 吸収：運動量 E/c と運動エネルギー E が両立する E は 2mc^2 だけ（v = 2c）
Es = sp.symbols('E', positive=True)
sols = sp.solve(sp.Eq(Es, (Es/c)**2/(2*m)), Es)
assert sols == [2*m*c*c]
# 照合用の文字式（(1) の関係から組み立てる）
E, mm, cc, hh, ph = sp.symbols('E m c h φ', positive=True)
lam = hh*cc/E; lamp = lam + hh*(1 - sp.cos(ph))/(mm*cc)
Ep_s = sp.simplify(hh*cc/lamp)
K_s = sp.simplify(E - Ep_s)
tan_s = sp.simplify(lam/lamp.subs(ph, sp.pi/2))
Kmax = sp.simplify(K_s.subs(ph, sp.pi))
vals = [{E: 0.3, mm: 1.3, cc: 1.1, hh: 0.8, ph: 1.2}, {E: 1.7, mm: 0.6, cc: 2.0, hh: 1.4, ph: 2.6}]
check(__file__, [('1', "λ'-λ", hh*(1 - sp.cos(ph))/(mm*cc)), ('2', "E'", Ep_s), ('2', 'K', K_s), ('3', 'tanθ', tan_s),
                 ('4', "E'", Ep4), ('4', 'K', K4), ('5', '(i) Kの最大値', Kmax)], vals=vals, tol=3e-3)

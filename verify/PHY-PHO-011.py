# 長方形の中性子干渉計：各経路の波数 ∫ ds/λ = ∫ m v(z)/h ds を高さごとの速さで数値積分し，差を正確に求めて近似式と比べる
import numpy as np, sympy as sp
from scipy.integrate import quad
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def waves(m, h, g, H, L, lam0):
    v0 = h/(m*lam0); v = lambda z: np.sqrt(v0**2 - 2*g*z)
    vert = quad(lambda z: m*v(z)/h, 0, H, epsabs=0, epsrel=1e-13)[0]
    I = L*m*v(0)/h + vert                     # P→Q（高さ 0）→S（上る）
    II = vert + L*m*v(H)/h                    # P→R（上る）→S（高さ H）
    return I - II
mo, ho, go = 1.7, 0.9, 2.3
for H, L, lam0 in [(0.3, 2.0, 0.01), (0.05, 7.0, 0.004)]:
    ex = waves(mo, ho, go, H, L, lam0)
    ap = mo**2*go*H*L*lam0/ho**2
    v0 = ho/(mo*lam0)
    print('Δn 正確', ex, ' 近似', ap, ' gH/v0^2', go*H/v0**2)
    assert abs(ex/ap - 1) < 2*go*H/v0**2       # 差は gH/v0^2 の程度
# (4) 実際の数値：m/h = 2.5e6, HL = 8e-4。H = 0.04, L = 0.02 として λ を 1.00e-10 m 変えたときの周期数を数え，そこから g を逆算
mh = 2.5e6; H, L = 0.04, 0.02; gtrue = 9.8
cyc = waves(mh, 1.0, gtrue, H, L, 2.5e-10) - waves(mh, 1.0, gtrue, H, L, 1.5e-10)
print('周期数', cyc)
assert abs(cyc - 4.9) < 0.01
g_from = 4.9/(mh**2*H*L*1.00e-10)
# 文字式
m, h, g, Hs, Ls, l0, K, la, lb, v0s = sp.symbols('m h g H L λ_0 K λ_a λ_b v_0', positive=True)
eps = sp.symbols('ε')
v0e = h/(m*l0); vHe = sp.sqrt(v0e**2 - 2*g*Hs)
dn_exact = Ls*m*(v0e - vHe)/h
dn1 = sp.series(dn_exact.subs(g, eps*g), eps, 0, 2).removeO().subs(eps, 1)     # g について1次
gsol = sp.solve(sp.Eq(dn1.subs(l0, lb) - dn1.subs(l0, la), K), g)[0]
ratio_v = dn1.subs({m: 4*m, l0: h/(4*m*v0s)}, simultaneous=True)/dn1.subs(l0, h/(m*v0s))     # 同じ速さ：λ = h/(4m v0)
ratio_l = dn1.subs(m, 4*m)/dn1
vals = [{m: 1.3, h: 0.7, g: 0.4, Hs: 0.6, Ls: 1.9, l0: 0.8, K: 3.0, la: 0.5, lb: 1.4, v0s: 2.2},
        {m: 0.6, h: 1.1, g: 0.9, Hs: 0.3, Ls: 2.4, l0: 1.6, K: 5.0, la: 0.9, lb: 1.2, v0s: 3.1}]
check(__file__, [('1', 'v_0', v0e), ('1', 'v_H', sp.sqrt(v0s**2 - 2*g*Hs)), ('2', 'Δn', dn1), ('3', 'g', gsol), ('4', 'g', g_from),
                 ('5', '(ii) 速さが同じ', sp.simplify(ratio_v)), ('5', '(ii) 波長が同じ', sp.simplify(ratio_l))], vals=vals, tol=1e-6)

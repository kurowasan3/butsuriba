# PHY-IND-074: 帯電した輪・円板と棒磁石．磁石の位置 z を動かしたときの磁束 Φ(ρ,z) を双極子の磁場の面積分で求め，
# 誘導電場の力のモーメントを時間で積分する（動かし方を2通り）
import numpy as np, sympy as sp
from scipy.integrate import quad
mu0, m, Q, a, M = sp.symbols('mu_0 m Q a M', positive=True)
pmu, pm, pQ, pa, pM = 1.0, 0.8, 1.3, 0.5, 2.0
def flux(rho, z):   # 双極子（向き +z，位置 (0,0,z)）の磁場の z 成分を半径 rho の円板で積分．z=0 は Φ=μ0 m/(2ρ)
    if abs(z) < 1e-12: return pmu*pm/(2*rho)
    # 円板を貫く磁束 = 2π ∫ Bz r dr．ベクトルポテンシャル A_φ = μ0 m ρ /(4π (ρ²+z²)^{3/2}) を使うと Φ = 2πρ A_φ
    return pmu*pm*rho**2/(2*(rho*rho + z*z)**1.5)
assert abs(flux(pa, 1e-9) - pmu*pm/(2*pa)) < 1e-6
# A_φ の式を Bz の面積分で確かめる
z0 = 0.3
Bz = lambda r: pmu*pm/(4*np.pi)*(3*z0*z0/(r*r + z0*z0)**2.5 - 1/(r*r + z0*z0)**1.5)
assert abs(2*np.pi*quad(lambda r: Bz(r)*r, 0, pa)[0] - flux(pa, z0)) < 1e-10
def angmom(rho, path, T=1.0, n=200000):
    t = np.linspace(0, T, n); z = path(t); Phi = np.array([flux(rho, zz) for zz in z])
    # 力のモーメント = q E ρ，2πρE = -dΦ/dt → 角運動量 = -(q/2π)ΔΦ（向き：Φ が減ると正）
    return -(1/(2*np.pi))*np.sum(np.diff(Phi))
for path in (lambda t: 50*t**2, lambda t: 80*t + 3*np.sin(20*t)**2):
    L1 = pQ*angmom(pa, path)
    assert abs(L1 - float((mu0*m*Q/(4*sp.pi*a)).subs({mu0: pmu, m: pm, Q: pQ, a: pa}))) < 1e-4*L1
# 円板
L3 = quad(lambda r: 2*pQ*r/pa**2*pmu*pm/(2*r)/(2*np.pi), 0, pa)[0]
assert abs(L3 - pmu*pm*pQ/(2*np.pi*pa)) < 1e-12
w4 = (4*np.pi*1e-7*1.0*1.0e-6)/(np.pi*1.0e-2*0.1**3)
assert abs(w4/4.0e-8 - 1) < 1e-9

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{mu0: 1.3, m: .8, Q: 1.3, a: .5, M: 2}, {mu0: .3, m: 2.8, Q: .1, a: 1.5, M: .2}]
check(__file__, [('1', 'ω_1', mu0*m*Q/(4*sp.pi*M*a**3)), ('2', 'ω_2', mu0*m*Q/(2*sp.pi*M*a**3)), ('3', 'L_3', mu0*m*Q/(2*sp.pi*a)),
                 ('3', 'ω_3', mu0*m*Q/(sp.pi*M*a**3)), ('4', 'ω_3', w4)], vals=vals)
print('OK')

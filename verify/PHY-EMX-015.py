# 磁化のエネルギー：液面の高さを「全エネルギー最小」で数値的に求め（仮想仕事と別の道），反磁性体の浮く高さを力のつり合いの数値解で求める
import numpy as np
from scipy.optimize import minimize_scalar, brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def h_min(chi, B, mu0, rho, g, A=1.0, Ares=1e6):
    # 管の液面を x 上げたときの全エネルギー：容器の液面は Ares で x*A/Ares 下がる（ほぼ 0）
    def U(x):
        drop = x*A/Ares
        Ug = rho*g*(A*x**2/2 + Ares*drop**2/2)          # 管と容器の液柱の重力の位置エネルギー（基準からの変化）
        Um = -chi*B**2/(2*mu0)*A*x                     # 磁場の中に入った体積 A x
        return Ug + Um
    return minimize_scalar(U, bounds=(0, 10*chi*B**2/(mu0*rho*g)+1), method='bounded', options={'xatol': 1e-12}).x
chi, B, mu0, rho, g = 3.5e-3, 0.80, 4*np.pi*1e-7, 1.1e3, 9.8
hn = h_min(chi, B, mu0, rho, g); print('h', hn)
# 反磁性体：上向きの力 = -d/dz(u) V,  u = chi_d B^2/(2 mu0)
def zlev(chid, rho, g, mu0, B0, L):
    Bz = lambda z: B0*(1 - z/L)
    dz = 1e-9
    force = lambda z: -(chid*Bz(z+dz)**2/(2*mu0) - chid*Bz(z-dz)**2/(2*mu0))/(2*dz) - rho*g
    z = brentq(force, 0, 0.999*L)
    # 安定性：force の傾きが負
    assert (force(z+1e-6) < 0) and (force(z-1e-6) > 0)
    return z
zn = zlev(4.5e-4, 2.2e3, 9.8, 4*np.pi*1e-7, 1.0, 1.0e-2); print('z', zn)
sets = [{'χ':0.02, 'B':1.3, 'mu_0':0.7, 'rho':2.0, 'g':9.8, 'χ_d':0.03}, {'χ':0.005, 'B':0.4, 'mu_0':0.01, 'rho':0.6, 'g':3.0, 'χ_d':0.2}]
check(__file__, [
 ('1', 'h', lambda s: h_min(s['χ'], s['B'], s['mu_0'], s['rho'], s['g'])),
 ('2', 'Δp', chi*B**2/(2*mu0)), ('2', 'h', hn*100),
 ('3', 'G', lambda s: s['mu_0']*s['rho']*s['g']/s['χ_d']), ('3', 'z', zn*100),
], vals=sets, tol=1e-2)

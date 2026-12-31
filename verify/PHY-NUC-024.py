# PHY-NUC-024：2電子の原子・イオンのエネルギー（遮蔽を入れたボーア模型）
import numpy as np, sympy as sp
from scipy.optimize import brentq
ER = 13.6
# ボーアの量子条件から水素型のエネルギーを数値で（単位：ER，半径 a0）：E = -Z^2/n^2 になることを力のつり合いと mvr = n ħ で
def bohr_E(Z, n):   # 原子単位（ħ=m=k e^2=1）：v=Z/n, r=n^2/Z, E=v^2/2 - Z/r（単位 2ER）
    r = brentq(lambda r: (n/r)**2/r - Z/r**2, 1e-6, 1e6); v = n/r
    return (0.5*v*v - Z/r)*2*ER
E_ion_Hep = -bohr_E(2, 1)
Z, n, E_R = sp.symbols('Z n E_R', positive=True)
Eout = lambda s: -float(s[E_R])/ER*bohr_E(float(s[Z])-1, int(s[n]))   # 電荷 (Z-1) の水素型
Eout3 = Eout({Z: 2, n: 3, E_R: ER})
Eg = -(24.6+E_ion_Hep)
sval = brentq(lambda s: -2*(2-s)**2*ER-Eg, 0, 1)
ELi = -2*(3-sval)**2*ER; ELi2 = bohr_E(3, 1)
ionLi = ELi2-ELi
Em = -2*(1-sval)**2*ER
assert Em > bohr_E(1, 1)        # H- は H + e より高い（模型 Q では不安定）
print(f'He+ {E_ion_Hep:.2f}  Eout(n=3) {Eout3:.3f}  Eg {Eg:.2f}  s {sval:.4f}  Li+ {ionLi:.2f}  E- {Em:.2f}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('2', 'E_out', Eout)], vals=[{Z: 2, n: 3, E_R: 1.7}, {Z: 3.4, n: 2, E_R: 0.8}], tol=1e-8,
      skip={(p, k): '下で照合' for p, k in [('1', 'エネルギー'), ('2', '値'), ('3', '基底状態'), ('3', 's'), ('4', 'エネルギー'), ('5', 'E_-')]})
check(__file__, [('1', 'エネルギー', E_ion_Hep), ('2', '値', Eout3), ('3', '基底状態', Eg), ('3', 's', sval), ('4', 'エネルギー', ionLi), ('5', 'E_-', Em)],
      vals={}, tol=1.5e-2, skip={('2', 'E_out'): '上で照合'})

# 泡の振動：水の運動エネルギーを球殻の数値積分で，位置エネルギー U(R)=∫(P0+2σ/R-p)4πR^2 dR を数値で作り，
# 2階の数値微分（ばね定数）と有効質量から角振動数を求めて照合
import numpy as np, sympy as sp
from scipy.integrate import quad
R, u, r, rho, g, P0, R0, x, s = sp.symbols('R u r rho gamma P_0 R_0 x sigma', positive=True)
def K_num(sv):
    Rv, uv, rh = float(sv[R]), float(sv[u]), float(sv[rho])
    return quad(lambda rr: 0.5*rh*4*np.pi*rr**2*(Rv**2*uv/rr**2)**2, Rv, np.inf)[0]
def U_fun(gv, P0v, R0v, sv, iso=False):
    pg0 = P0v + 2*sv/R0v; gg = 1.0 if iso else gv
    return lambda Rv: quad(lambda q: (P0v + 2*sv/q - pg0*(R0v/q)**(3*gg))*4*np.pi*q**2, R0v, Rv)[0]
def omega(sv, iso=False, sig=True):
    gv, P0v, R0v, rh = float(sv[g]), float(sv[P0]), float(sv[R0]), float(sv[rho]); sgv = float(sv[s]) if sig else 0.0
    U = U_fun(gv, P0v, R0v, sgv, iso); h = 1e-4*R0v
    k = (U(R0v + h) - 2*U(R0v) + U(R0v - h))/h**2
    meff = 2*K_num({R: R0v, u: 1.0, rho: rh})       # K = (1/2) m_eff u^2
    return np.sqrt(k/meff)
def Ux(sv):
    gv, P0v, R0v, xv = float(sv[g]), float(sv[P0]), float(sv[R0]), float(sv[x])*1e-3   # x は小さくして2次の係数を比べる
    Uf = U_fun(gv, P0v, R0v, 0.0)
    return (Uf(R0v + xv) + Uf(R0v - xv))/2/1e-6        # ±x の平均で3次の項を消す
def pres(sv):
    gv, P0v, R0v, xv = float(sv[g]), float(sv[P0]), float(sv[R0]), float(sv[x])
    e = 1e-6; return P0v + (P0v*(R0v/(R0v + e*xv))**(3*gv) - P0v)/e     # 1次の項だけを取り出す
vals = [{R: 1.3, u: 0.7, r: 2.1, rho: 1.1, g: 1.4, P0: 2.3, R0: 0.9, x: 0.6, s: 0.5}, {R: 0.6, u: 1.9, r: 1.4, rho: 0.8, g: 1.67, P0: 1.2, R0: 1.7, x: 0.3, s: 1.1}]
f_num = lambda sv: omega(sv, sig=False)/(2*np.pi)
w_small = lambda sv: omega({**sv, P0: 1e-7}, iso=True)
f3 = omega({g: 1.4, P0: 1.0e5, R0: 1.0e-3, rho: 1.0e3, s: 0.0}, sig=False)/(2*np.pi)
R03 = 1.0e-3*f3/1.0e3*1e3        # f は R0 に反比例 → f=1 kHz の半径 [mm]
print(f3, R03)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'v', lambda sv: float(sv[R])**2*float(sv[u])/float(sv[r])**2), ('1', 'K', K_num), ('2', '圧力', pres), ('2', 'U', Ux), ('2', 'f', f_num),
                 ('4', 'ω', omega), ('5', '倍率', lambda sv: 2*K_num({R: 1.0, u: 1.0, rho: 1.0})/(4/3*np.pi)), ('5', 'ω', w_small)], vals=vals, tol=2e-4,
      skip={('3', 'fの値'): '下で照合', ('3', '半径'): '下で照合'})
check(__file__, [('3', 'fの値', float(f'{f3:.2g}')), ('3', '半径', float(f'{R03:.2g}'))], tol=1e-6,
      skip={('1', 'v'): '上で照合', ('1', 'K'): '上で照合', ('2', '圧力'): '上で照合', ('2', 'U'): '上で照合', ('2', 'f'): '上で照合', ('4', 'ω'): '上で照合', ('5', '倍率'): '上で照合', ('5', 'ω'): '上で照合'})

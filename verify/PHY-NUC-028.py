# PHY-NUC-028：冷たい天体の大きさの上限（つぶれ始める条件を数値で解く）
import numpy as np, sympy as sp
from scipy.optimize import brentq
k_e2, G_, mp_, a_ = 2.3e-28, 6.67e-11, 1.67e-27, 1.06e-10
Gam = k_e2/(G_*mp_**2)
def crush(Gv, mp, ke2, a):
    # N について解く：G (N mp) mp / (a N^{1/3}) = ke2 / a   （log N で解く）
    lN = brentq(lambda x: np.log(Gv*mp*mp) + (2/3)*x - np.log(ke2), -200, 400)
    N = np.exp(lN); return N*mp, a*N**(1/3)
Mc, Rc = crush(G_, mp_, k_e2, a_)
# 問題文で与えた丸めた Γ を使う値（解答の数値はこちら）
Mc_r, Rc_r = mp_*1.3e54, a_*1.1e18
M4 = 1000*Mc_r; R4 = Rc_r*1000**(-1/3)
h_, c_ = 6.63e-34, 3.0e8
Mstar = mp_*(h_*c_/(2*np.pi*G_*mp_**2))**1.5
alpha = k_e2*2*np.pi/(h_*c_)
print(f'Γ={Gam:.3e} Mc={Mc:.3e} Rc={Rc:.3e}  Mc/M*={Mc/Mstar:.4e} α^1.5={alpha**1.5:.4e} (α=1/{1/alpha:.1f})')
assert abs(Mc/Mstar/alpha**1.5-1) < 1e-9
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
a, M, mp, Gm, al = sp.symbols('a M m_p Γ alpha', positive=True)
sets = [{a: 1.3, M: 2.2, mp: 0.7, Gm: 3.1, al: 0.4}, {a: 0.6, M: 0.9, mp: 1.8, Gm: 5.5, al: 1.7}]
def McRc(s, i):   # Γ を与えて，G=1，ke2=Γ mp^2 として数値で解く
    mpv = float(s[mp]); return crush(1.0, mpv, float(s[Gm])*mpv**2, float(s[a]))[i]
def ratio_sym(s):  # α を与え，hc=2π ke2/α とした M_c/M_* を数値で
    alv = float(s[al]); ke2 = 1.0; mpv = 1.0; Gv = 1e-3
    hc = 2*np.pi*ke2/alv
    return crush(Gv, mpv, ke2, 1.0)[0]/(mpv*(hc/(2*np.pi*Gv*mpv**2))**1.5)
check(__file__, [('2', 'R', lambda s: float(s[a])*(float(s[M])/float(s[mp]))**(1/3)), ('2', 'M_c', lambda s: McRc(s, 0)), ('2', 'R_c', lambda s: McRc(s, 1)),
                 ('5', '比', ratio_sym)], vals=sets, tol=1e-8,
      skip={(p, k): '下で照合' for p, k in [('1', 'Γ'), ('3', 'M_cの値'), ('3', 'R_cの値'), ('3', '質量の倍'), ('3', '半径の倍'), ('4', '質量'), ('4', '半径'), ('5', '値')]})
check(__file__, [('1', 'Γ', Gam), ('3', 'M_cの値', Mc_r), ('3', 'R_cの値', Rc_r), ('3', '質量の倍', Mc/1.9e27), ('3', '半径の倍', Rc/7.0e7),
                 ('4', '質量', M4), ('4', '半径', R4), ('5', '値', (1/137)**1.5)], vals={}, tol=4e-2,
      skip={(p, k): '上で照合' for p, k in [('2', 'R'), ('2', 'M_c'), ('2', 'R_c'), ('5', '比')]})

# リニア誘導モーター：はしご回路をキルヒホッフの法則（節点の連立方程式）で解き，運動方程式を数値積分して終端速度を求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def ladder_current(N, r, emf, k=3):
    """上のレールの節点電位 φ_j（下のレールを 0）。棒 j は上下をつなぎ，棒 k に起電力 emf（下→上）。レールは抵抗0なので上は全部1つの節点"""
    # 上のレールは1節点：Σ_j (φ - emf_j)/r = 0
    emfs = np.zeros(N); emfs[k] = emf
    phi = np.sum(emfs/r)/(N/r)
    I = (emfs - phi)/r          # 各棒を下→上に流れる電流
    return I[k], I
B, ell, u = 0.50, 0.20, 10.0
N, r = 10, 9.0e-3
Ik, I = ladder_current(N, r, B*ell*u)
Rnum = B*ell*u/Ik
assert abs(I.sum()) < 1e-9
def force(v):
    Ik, _ = ladder_current(N, r, B*ell*(u - v)); return Ik*B*ell
acc0 = force(0)/2.0
F0 = 4.0
s = solve_ivp(lambda t, y: [(force(y[0]) - F0)/2.0], (0, 60), [0.0], rtol=1e-10)
vt = s.y[0, -1]
Ik, _ = ladder_current(N, r, B*ell*(u - vt)); PJ = Ik**2*Rnum
Pin = force(vt)*u
eta = force(vt)*vt/Pin
assert abs(Pin - (force(vt)*vt + PJ)) < 1e-9
F12 = force(12.0); Prec = -F12*u

Bs, ls, us, vs, Rs, Ns, rs = sp.symbols('B l u v R N r', positive=True)
def sym(Bv, lv, uv, vv, Nv, rv):
    Rv = ladder_current(Nv, rv, 1.0)[0]**-1
    Iv = ladder_current(Nv, rv, Bv*lv*(uv - vv))[0]
    return Rv, Iv, Iv*Bv*lv, Iv**2*Rv, vv/uv
sets = [(0.7, 1.3, 2.1, 0.8, 4, 0.6), (1.4, 0.5, 3.3, 1.9, 7, 1.7)]
vals = [{Bs: a, ls: b, us: c, vs: d, Ns: e, rs: f, Rs: sym(a, b, c, d, e, f)[0]} for a, b, c, d, e, f in sets]
pk = lambda i: (lambda s: sym(s[Bs], s[ls], s[us], s[vs], int(s[Ns]), s[rs])[i])
check(__file__, [('1', 'I', pk(1)), ('1', 'R', pk(0)), ('1', 'Rの値', Rnum),
                 ('2', 'F', pk(2)), ('2', '加速度', acc0),
                 ('3', 'P_J', pk(3)), ('3', 'η', pk(4)),
                 ('4', 'v', vt), ('4', 'η', eta), ('4', 'P_J', PJ),
                 ('5', 'F', F12), ('5', '受け取る仕事率', Prec)], vals=vals, tol=1e-5)

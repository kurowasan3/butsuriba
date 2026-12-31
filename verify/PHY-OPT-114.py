# PHY-OPT-114 直交する偏光板つき 2 スリット：ジョーンズ・ベクトルを厳密な経路長で足し合わせ，スクリーンの明るさを数値で調べる
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def proj(t):
    a = np.array([np.cos(t), np.sin(t)]); return np.outer(a, a)
P1, P2 = proj(np.pi / 4), proj(-np.pi / 4)
def screen(J, lam, d, L, beta=None, u=None):
    if u is None: u = np.linspace(-3 * lam * L / d, 3 * lam * L / d, 6001)
    k = 2 * np.pi / lam
    r1 = np.sqrt(L**2 + (u - d / 2)**2); r2 = np.sqrt(L**2 + (u + d / 2)**2)   # S1 が x>0 の側
    E = (P1 @ J)[:, None] * np.exp(1j * k * (r1 - L)) + (P2 @ J)[:, None] * np.exp(1j * k * (r2 - L))
    if beta is not None: E = proj(beta) @ E
    return u, np.sum(np.abs(E)**2, axis=0)
def mixed(Ix, Iy, lam, d, L, beta=None, u=None):     # x 偏光と y 偏光の干渉しない混合
    u, a = screen(np.array([np.sqrt(Ix), 0j]), lam, d, L, beta, u)
    _, b = screen(np.array([0j, np.sqrt(Iy)]), lam, d, L, beta, u)
    return u, a + b
vis = lambda I: (I.max() - I.min()) / (I.max() + I.min())
lam_, d_, L_ = 6e-7, 3e-4, 1.2
I1 = 1.0   # 1 スリット・偏光板なしの明るさ = |J|^2
u, I = screen(np.array([1.0, 0j]), lam_, d_, L_)
assert vis(I) < 1e-9 and abs(I.mean() - I1) < 1e-9
u, I = screen(np.array([1.0, 0j]), lam_, d_, L_, beta=0.0)
IO = I[len(u) // 2]
pk = u[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]
# (3) I_max/I_min = 9 で O が明線
u, I = mixed(0.9, 0.1, lam_, d_, L_, beta=0.0)
assert abs(I.max() / I.min() - 9) < 1e-6 and abs(I[len(u) // 2] - I.max()) < 1e-6
Pval = (0.9 - 0.1) / (0.9 + 0.1)
# (4) 縞が消える β を走査
bs = np.radians(np.linspace(1, 89, 881))
Vb = np.array([vis(mixed(0.7, 0.3, lam_, d_, L_, beta=b, u=np.linspace(-3e-3, 3e-3, 801))[1]) for b in bs])
b0 = np.degrees(bs[np.argmin(Vb)])
# (5) 自然光・円偏光
u, Iu = mixed(0.5, 0.5, lam_, d_, L_, beta=0.0); assert vis(Iu) < 1e-9
u, Ic = screen(np.array([1, 1j]) / np.sqrt(2), lam_, d_, L_, beta=0.0)
u2, I2 = screen(np.array([1.0, 0j]), lam_, d_, L_, beta=0.0)
pc = u[1:-1][(Ic[1:-1] > Ic[:-2]) & (Ic[1:-1] >= Ic[2:])]
shift = np.min(np.abs(pc[:, None] - pk[None, :]))
Ix, Iy, lam, d, L, P, beta, I_1 = sp.symbols('I_x I_y lambda d L P beta I_1', positive=True)
sets = [{Ix: 0.8, Iy: 0.3, lam: 6e-7, d: 3e-4, L: 1.2, P: 0.6, beta: 0.3, I_1: 1.0}, {Ix: 0.2, Iy: 0.5, lam: 5e-7, d: 2e-4, L: 0.9, P: 0.3, beta: 1.1, I_1: 1.0}]
def sp_(v):
    u, I = screen(np.array([1.0, 0j]), v[lam], v[d], v[L], beta=0.0)
    p = u[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]; return np.mean(np.diff(p))
def V3(v): return vis(mixed(v[Ix], v[Iy], v[lam], v[d], v[L], beta=0.0)[1])
def V4(v):
    Pp = v[P]; return vis(mixed((1 + Pp) / 2, (1 - Pp) / 2, 6e-7, 3e-4, 1.2, beta=v[beta])[1])
def sh(v):
    u, Ic = screen(np.array([1, 1j]) / np.sqrt(2), v[lam], v[d], v[L], beta=0.0)
    _, I0 = screen(np.array([1.0, 0j]), v[lam], v[d], v[L], beta=0.0)
    a = u[1:-1][(Ic[1:-1] > Ic[:-2]) & (Ic[1:-1] >= Ic[2:])]; b = u[1:-1][(I0[1:-1] > I0[:-2]) & (I0[1:-1] >= I0[2:])]
    return np.min(np.abs(a[:, None] - b[None, :]))
check(__file__, [('1', '明るさ', lambda v: v[I_1] * screen(np.array([1.0, 0j]), 6e-7, 3e-4, 1.2)[1].mean()),
                 ('2', 'I_O', lambda v: v[I_1] * IO), ('2', '間隔', sp_), ('3', 'V', V3), ('3', 'P', Pval),
                 ('4', 'V', V4), ('4', 'β', b0), ('5', 'V', vis(Ic)), ('5', 'ずれ', sh)],
      vals=sets, tol=5e-3)

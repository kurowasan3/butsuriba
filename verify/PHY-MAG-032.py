# PHY-MAG-032 検算：ビオ・サバールの法則を導線に沿って数値積分し（半無限の脚は十分長く打ち切る），各点の磁場を求める
import sys, pathlib
import numpy as np, sympy as sp
from scipy.integrate import quad
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

mu0, I, a = 1.3, 0.7, 0.9
def Bz_segment(P, A, Bv):
    """A→B の直線電流が点 P (z=0 面内) につくる磁場の z 成分（μ0 I/4π ∫ dl × r / r^3）"""
    A, Bv, P = map(np.array, (A, Bv, P)); L = np.linalg.norm(Bv - A); u = (Bv - A)/L
    def f(s):
        q = A + u*s; r = P - q
        return (u[0]*r[1] - u[1]*r[0])/np.linalg.norm(r)**3
    return mu0*I/(4*np.pi)*quad(f, 0, L, limit=400, points=None)[0]
def Bz_semi(P, A, u):        # A から u の向きに無限に続く導線（変数変換で無限遠まで積分）
    A, u, P = map(np.array, (A, u, P))
    def f(s):
        q = A + u*s; r = P - q
        return (u[0]*r[1] - u[1]*r[0])/np.linalg.norm(r)**3
    foot = max(0.0, float(np.dot(P - A, u)))          # 垂線の足で積分区間を分ける
    lo = max(0.0, foot - 50.0)
    s1 = (quad(f, 0, lo, limit=400)[0] if lo > 0 else 0.0) + (quad(f, lo, foot, limit=400)[0] if foot > 0 else 0.0)
    s2 = quad(f, foot, foot + 50.0, limit=400)[0] + quad(f, foot + 50.0, np.inf, limit=400)[0]
    return mu0*I/(4*np.pi)*(s1 + s2)
def Bz(P):   # 右の脚：無限遠 → (a,0)（-y の電流），つなぎ：(a,0)→(-a,0)，左の脚：(-a,0) → +∞
    right = -Bz_semi(P, (a, 0), (0, 1))          # 向きを逆にした電流
    bar = Bz_segment(P, (a, 0), (-a, 0))
    left = Bz_semi(P, (-a, 0), (0, 1))
    return right + bar + left
y = 0.63; c = 1.7
BP = -Bz((0, y)); BQ = Bz((0, -c))
assert BQ > 0                                    # 裏から表
Bfar = -Bz((0, 4000.0))
# B = 1.5 × 極限 となる y を数値で探す
from scipy.optimize import brentq
y15 = brentq(lambda t: -Bz((0, t)) - 1.5*2*mu0*I/(2*np.pi*a), 0.05, 5)
cfar = 60.0; Bq_far = Bz((0, -cfar))
ys, cs, as_, ms, Is = sp.symbols('y c a mu_0 I', positive=True)
# (5) 折り返したヘアピン（脚は -∞ 側，つなぎの電流は +x）を重ねると無限の2本になることを確かめる
def Bz_mirror(P):
    right = Bz_semi(P, (a, 0), (0, -1))           # +∞ ではなく -∞ へ：電流は -y 向き = 足から外へ
    bar = Bz_segment(P, (-a, 0), (a, 0))
    left = -Bz_semi(P, (-a, 0), (0, -1))
    return right + bar + left
for Pt in ((0.2, 0.3), (0.0, 0.8), (1.5, -0.4)):
    tot = Bz(Pt) + Bz_mirror(Pt)
    x0 = Pt[0]
    pair = -mu0*I/(2*np.pi)*(1/abs(x0 + a)*np.sign(x0 + a) + 1/abs(a - x0)*np.sign(a - x0))
    assert abs(tot - pair) < 1e-6, (Pt, tot, pair)
inf_pair = mu0*I/(np.pi*a)
# (2) y ≪ a の近似：y を小さくして比をとる
ysm = 1e-3; Bsm = -Bz((0, ysm))
assert abs(Bsm/(mu0*I/(2*np.pi*ysm)) - 1) < 2e-3
# (4) c = y のとき B - B' を数値で
BQy = Bz((0, -y))
check(__file__, [('2', 'B_∞', Bfar), ('2', 'y', y15), ('2', '近似式', Bsm*ysm/y),
                 ('3', "B'", BQ), ('3', '近似式', lambda v: Bq_far*cfar**2/c**2), ('4', "B-B'", BP - BQy)],
      vals=[{ys: y, cs: c, as_: a, ms: mu0, Is: I}], tol=2e-3)
# (1) の式（記述欄）も数値と照合
assert abs(BP - mu0*I/(2*np.pi*a)*(1 + np.sqrt(y*y + a*a)/y)) < 1e-6

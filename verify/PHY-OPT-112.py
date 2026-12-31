# PHY-OPT-112 鏡の面をもつプリズム：ベクトルの屈折の式で光線を追跡し，もどる条件・向きのずれを数値で求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.optimize import brentq
from anscheck import check
def refract(d, nrm, n1, n2):     # nrm は d と向かい合う向きの単位法線
    c = -np.dot(nrm, d); r = n1 / n2
    k = 1 - r * r * (1 - c * c); assert k > 0
    return r * d + (r * c - np.sqrt(k)) * nrm
def trace(i, n, al):
    # 面 PR を x 軸，P を原点．面 PQ は x 軸と角 al．外向き法線 nPQ
    nPQ = np.array([-np.sin(al), np.cos(al)])
    # 入射光：外向き法線から角 i だけ（P から遠ざかる側へ）傾いた向きから入る
    rot = lambda v, t: np.array([v[0] * np.cos(t) - v[1] * np.sin(t), v[0] * np.sin(t) + v[1] * np.cos(t)])
    d = -rot(nPQ, -i)
    d1 = refract(d, nPQ, 1.0, n)
    d2 = d1 * np.array([1, -1])                 # 鏡 PR（y=0）で反射
    d3 = refract(d2, -nPQ, n, 1.0)
    dev = np.arccos(np.clip(np.dot(d3, -d), -1, 1))   # 入射光の逆向きからのずれ
    return d1, d3, d, dev
def retro_i(n, al):
    f = lambda i: trace(i, n, al)[1] @ (-trace(i, n, al)[2]) - 1 + 0 * i
    def g(i):
        _, d3, d, _ = trace(i, n, al); return d3[0] * (-d[1]) - d3[1] * (-d[0])
    return brentq(g, 0.65, 1.45)
al_ = np.pi / 6
i0 = retro_i(1.52, al_)
assert abs(np.sin(i0) - 0.76) < 1e-9
assert abs(trace(i0, 1.52, al_)[0][0]) < 1e-9        # 鏡に垂直
De = trace(i0, 1.52 + 2.6e-4, al_)[3]
Di = retro_i(1.52 + 2.6e-4, al_) - i0
assert Di > 0
n, al, i, Dn = sp.symbols('n alpha i Delta', positive=True)
sets = [{n: 1.52, al: np.pi / 6, Dn: 1e-5}, {n: 1.65, al: 0.4, Dn: 2e-5}]
def iset(v): return retro_i(v[n], v[al])
for v in sets: v[i] = iset(v)
# 採点器は「Δn」を Δ と n の積として読むので，屈折率の差は Δ·n として与える
def de(v): return trace(v[i], v[n] + v[Dn] * v[n], v[al])[3]
def di(v): return retro_i(v[n] + v[Dn] * v[n], v[al]) - v[i]
# (5) 折り返した頂角 2α のプリズムでのふれの角：入射光と（折り返した）出射光の向きの角
def delta(v):
    d1, d3, d, _ = trace(v[i], v[n], v[al])
    d3u = d3 * np.array([1, -1])     # 鏡に関して折り返した出射光
    return np.arccos(np.clip(d @ d3u, -1, 1))
check(__file__, [('1', 'sin i', lambda v: np.sin(v[i])), ('1', '値', np.sin(i0)), ('2', 'Δe', de),
                 ('3', 'Δe', De), ('3', '間隔', 0.30 * De), ('4', 'Δi', di), ('4', '値', Di),
                 ('5', '頂角', np.degrees(2 * al_)), ('5', 'δ', delta)],
      vals=sets, tol=5e-3)

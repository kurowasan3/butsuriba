# PHY-OPT-103：焦点から測った距離（光線を2本追って像の位置と倍率を出し，移動量・焦点距離・縦倍率を数値で確かめる）
import numpy as np, sympy as sp
from scipy.optimize import fsolve
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def image(a, f, h=1e-3):
    """L の前方 a の物体の先端から出た2本の光線（光軸に平行・中心を通る）の交点 → (L からの距離, 倍率の大きさ)"""
    # 平行な光線：L で高さ h，傾き -h/f。中心を通る光線：傾き -h/a
    b = (h - 0) / (h / f - h / a)       # h - (h/f) b = -(h/a) b
    return b, abs(-(h / a) * b) / h
f, p, q, m1, m2, u, ell = sp.symbols('f p q m_1 m_2 u ℓ', positive=True)
def from_p(v):
    F, P = float(v[f]), float(v[p]); b, m = image(F + P, F); return m
def from_q(v):  # 像側の距離 q を与えて物体を逆に探す（光の逆進性は使わず数値で解く）
    F, Q = float(v[f]), float(v[q]); a = fsolve(lambda A: image(A[0], F)[0] - (F + Q), [3 * F])[0]
    return image(a, F)[1]
def w_of(v):    # 倍率 m1 → m2 の2配置を数値で作り，w を u, m1, m2 で表した答えと比べる
    M1, M2, U = float(v[m1]), float(v[m2]), float(v[u])
    # u と m1, m2 を満たす f を数値で探す
    def cfg(F, M):
        return fsolve(lambda A: image(A[0], F)[1] - M, [F * (1 + 1 / M)])[0]
    F = fsolve(lambda Fv: cfg(Fv[0], M1) - cfg(Fv[0], M2) - U, [1.0])[0]
    a1, a2 = cfg(F, M1), cfg(F, M2)
    return image(a2, F)[0] - image(a1, F)[0], F
vals = [{f: 1.7, p: 0.9, q: 2.6, m1: 0.6, m2: 2.3, u: 1.4, ell: 0.3}, {f: 0.8, p: 2.1, q: 0.5, m1: 1.3, m2: 4.1, u: 0.7, ell: 0.11}]
fw = lambda v: w_of(v)[0]
ff = lambda v: w_of(v)[1]
def flong(v):  # 縦倍率：倍率 m の位置に置いた小さな棒の像の長さ（m1 を m とみる）
    F = 1.3; M = float(v[m1]); a = F * (1 + 1 / M); e = 1e-5 * float(v[ell])
    return abs(image(a - e / 2, F)[0] - image(a + e / 2, F)[0]) / 1e-5
# f の答え w/(m_2-m_1) は w を含むので，数値で作った配置の w を vals に入れて比べる
pq = [abs(image(float(v[f]) + float(v[p]), float(v[f]))[0] - float(v[f])) * float(v[p]) - float(v[f]) ** 2 for v in vals]
assert max(map(abs, pq)) < 1e-9                           # pq = f^2
wsym = sp.Symbol('w', positive=True); msym = sp.Symbol('m', positive=True); lsym = sp.Symbol('l', positive=True)   # 答えの ℓ は l と読まれる
check(__file__, [('1', 'pで', from_p), ('1', 'qで', from_q), ('2', 'w', fw), ('2', 'f', ff),
                 ('4', '長さ', lambda v: flong({m1: v[msym], ell: v[lsym]}))],
      vals=[{**v, wsym: w_of(v)[0], msym: v[m1] + 0.4, lsym: v[ell]} for v in vals], tol=1e-5,
      skip={k: '下で照合' for k in [('3', 'm_2'), ('3', 'f'), ('3', 'はじめの距離'), ('4', '倍率'), ('5', 'm_1 m_2')]})
# (3) 数値：m1=0.50, u=6.0, w=9.0 から f, m2 を数値で探す
def eqs(x):
    F, M2 = x; a1 = F * (1 + 1 / 0.50)
    a2 = fsolve(lambda A: image(A[0], F)[1] - M2, [F * (1 + 1 / M2)])[0]
    return [a1 - a2 - 6.0, image(a2, F)[0] - image(a1, F)[0] - 9.0]
F3, M23 = fsolve(eqs, [3.0, 2.5], xtol=1e-12)
assert abs(image(F3 * 3, F3)[1] - 0.50) < 1e-9
# (4) 立方体：奥行き/横 = 縦倍率/横倍率；L に近い面の像が遠い側（a が小さいほど b が大きい）
r4 = flong({m1: 3.0, ell: 1.0}) / 3.0
assert image(4.0, 1.0)[0] > image(4.1, 1.0)[0]
# (5) u = w となる2つの配置の倍率の積
def bessel(F=1.0, M1=0.4):
    a1 = F * (1 + 1 / M1); b1 = image(a1, F)[0]
    a2 = fsolve(lambda A: (a1 - A[0]) - (image(A[0], F)[0] - b1), [b1])[0]
    return image(a1, F)[1] * image(a2, F)[1]
check(__file__, [('3', 'm_2', M23), ('3', 'f', F3), ('3', 'はじめの距離', 3 * F3), ('4', '倍率', r4), ('5', 'm_1 m_2', bessel())], vals={}, tol=1e-5,
      skip={k: '上で照合' for k in [('1', 'pで'), ('1', 'qで'), ('2', 'w'), ('2', 'f'), ('4', '長さ')]})

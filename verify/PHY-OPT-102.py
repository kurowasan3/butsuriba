# PHY-OPT-102：正四角錐のプリズム（3次元のベクトルで屈折させた光線を多数追い，底面・スクリーンでの到達点を調べる）
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
n = np.sqrt(3.0)
def refract(d, N, n1, n2):
    """単位ベクトル d が法線 N（d と逆向き側を向く）の面で屈折"""
    c = -d @ N; r = n1 / n2; k = 1 - r * r * (1 - c * c)
    assert k > 0, '全反射'
    return r * d + (r * c - np.sqrt(k)) * N
def trace(a, x1, y1, L=0.0):
    h = np.sqrt(3) * a
    z = h * (1 - x1 / a)                                    # x>0 の側面（|y|<=x）上の点
    N = np.array([np.sin(np.pi / 3), 0, np.cos(np.pi / 3)])  # 外向き法線（上向き・x 正）
    d = refract(np.array([0, 0, -1.0]), N, 1, n)
    P = np.array([x1, y1, z]) + z / -d[2] * d               # 底面 z=0 へ
    # 途中で他の側面の外に出ないか：各高さで |x|,|y| <= a - z/√3
    for s in np.linspace(0, 1, 50):
        Q = np.array([x1, y1, z]) + s * (P - np.array([x1, y1, z]))
        assert max(abs(Q[0]), abs(Q[1])) <= a - Q[2] / np.sqrt(3) + 1e-9
    din = d.copy(); d2 = refract(d, np.array([0, 0, 1.0]), n, 1)
    S = P + L / -d2[2] * d2
    return din, d2, P, S
din, dout, _, _ = trace(1.0, 0.4, 0.1)
ang_in = np.degrees(np.arccos(-din[2])); ang_out = np.degrees(np.arccos(-dout[2])); assert din[0] < 0 and dout[0] < 0
x1s, a_s, I0, Ls = sp.symbols('x_1 a I_0 L', positive=True)
fX = lambda v: trace(float(v[a_s]), float(v[x1s]), 0.0)[2][0]
# 面積と強さ：側面（真上から見て面積 a^2）の格子点が底面で占める範囲 → 写像のヤコビアン
def area(v):
    A = float(v[a_s]); e = 1e-4
    p0 = trace(A, 0.5 * A, 0.1 * A)[2]; px = trace(A, 0.5 * A + e, 0.1 * A)[2]; py = trace(A, 0.5 * A, 0.1 * A + e)[2]
    u_, w_ = (px - p0)[:2], (py - p0)[:2]
    J = abs(u_[0] * w_[1] - u_[1] * w_[0]) / e ** 2
    return J * A * A
inten = lambda v: float(v[I0]) * float(v[a_s]) ** 2 / area(v)
# (3) O に届く光：各側面で底面の O に届く入射点を探し，そこでの引き伸ばし（ヤコビアン）から強さを足し合わせる
from scipy.optimize import brentq as _bq
def strength_at_O(A=1.0):
    tot = 0.0
    for k in range(4):     # 4面は 90° ずつ回した同じ形：x>0 の面の結果を回して O（回転の中心）に当てはめる
        x1 = _bq(lambda q: trace(A, q, 0.0)[2][0], 1e-6, A)
        if abs(0.0) <= x1:  # 入射点 (x1, 0) は側面上（|y|<=x1）
            e = 1e-5; p0 = trace(A, x1, 0)[2]; px = trace(A, x1 + e, 0)[2]; py = trace(A, x1, e)[2]
            J = abs((px - p0)[0] * (py - p0)[1] - (px - p0)[1] * (py - p0)[0]) / e ** 2
            tot += 1 / J
    return tot
mult = strength_at_O()
# (4) スクリーン上で4つが分かれる L：x>0 面の点群と y>0 面（90° 回転）・x<0 面の点群の最小距離が正になる L
def separated(A, L):
    """x>0 の面の頂点近く・底の2隅から出た光のスクリーン上の点（写像は1次式なので三角形）と，回した三角形の重なりを
    細かい点で調べる。重なる点の割合を返す"""
    tri = np.array([trace(A, x1, y1, L)[3][:2] for x1, y1 in ((1e-9, 0), (A, -A), (A, A))])
    def inside(P, T):
        (x1, y1), (x2, y2), (x3, y3) = T
        d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        l1 = ((y2 - y3) * (P[:, 0] - x3) + (x3 - x2) * (P[:, 1] - y3)) / d
        l2 = ((y3 - y1) * (P[:, 0] - x3) + (x1 - x3) * (P[:, 1] - y3)) / d
        return (l1 > 0) & (l2 > 0) & (1 - l1 - l2 > 0)
    w = np.random.default_rng(1).random((200000, 3)); w /= w.sum(1, keepdims=True)
    P = w @ tri                                         # 三角形の中の一様な点
    rot = tri @ np.array([[0, 1], [-1, 0]]); opp = -tri
    return (inside(P, rot) | inside(P, opp)).mean()
from scipy.optimize import brentq
def Lmin(v):
    A = float(v[a_s]); lo, hi = 0.1 * A, 3 * A
    for _ in range(40):                                   # 重なりが 0 になる最小の L を二分法で
        mid = (lo + hi) / 2
        if separated(A, mid) > 0: lo = mid
        else: hi = mid
    return hi
vals = [{x1s: 0.37, a_s: 1.0, I0: 2.0}, {x1s: 1.3, a_s: 2.2, I0: 0.7}]
check(__file__, [('2', 'X', fX), ('2', '面積', area), ('2', '強さ', inten)], vals=vals, tol=1e-6,
      skip={k: '下で照合' for k in [('1', '物質の中'), ('1', '出たあと'), ('3', 1), ('4', '最小値')]})
lm = Lmin({a_s: 3.0})
check(__file__, [('1', '物質の中', ang_in), ('1', '出たあと', ang_out), ('3', 1, mult), ('4', '最小値', lm)], vals={}, tol=2e-2,
      skip={('2', 'X'): '上で照合', ('2', '面積'): '上で照合', ('2', '強さ'): '上で照合'})
print('L_min（数値）=', lm, ' 2a/√3 =', 6 / np.sqrt(3))

# PHY-FEQ-033 斜張橋の模型：各点（A_k，P，O，橋げた）の力のつり合いを連立1次方程式として数値で解く
import sys, pathlib, math
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def solve(H, d, W, b, n=4):
    # 未知数：T_1..T_n, T_B, C（塔の圧縮）, N（橋台が橋げたを押す力），橋げたの区間の圧縮 F_1..F_{n}（O〜A1, A1〜A2, …）
    nu = n + 3 + n; iT = lambda k: k - 1; iB, iC, iN = n, n + 1, n + 2; iF = lambda j: n + 3 + j
    A = []; rhs = []
    for k in range(1, n + 1):           # 点 A_k：鉛直 T_k H/l = W，水平 −T_k x/l + F_{k-1}(左から押す反作用) ...
        x = k * d; l = math.hypot(H, x)
        r = np.zeros(nu); r[iT(k)] = H / l; A.append(r); rhs.append(W)
        r = np.zeros(nu); r[iT(k)] = -x / l           # ケーブルは A_k を左へ引く
        r[iF(k - 1)] = 1.0                            # 左の区間の圧縮は A_k を右へ押す
        if k < n: r[iF(k)] = -1.0                     # 右の区間の圧縮は A_k を左へ押す
        A.append(r); rhs.append(0.0)
    r = np.zeros(nu); r[iN] = 1; r[iF(0)] = -1; A.append(r); rhs.append(0.0)   # 橋台：N = O〜A1 の圧縮
    lb = math.hypot(H, b)
    r = np.zeros(nu)                                   # P の水平：右へ ΣT_k x/l，左へ T_B b/lb
    for k in range(1, n + 1): r[iT(k)] = k * d / math.hypot(H, k * d)
    r[iB] = -b / lb; A.append(r); rhs.append(0.0)
    r = np.zeros(nu)                                   # P の鉛直：下向きの張力成分の和 = 塔の圧縮 C
    for k in range(1, n + 1): r[iT(k)] = H / math.hypot(H, k * d)
    r[iB] = H / lb; r[iC] = -1; A.append(r); rhs.append(0.0)
    x = np.linalg.lstsq(np.array(A), np.array(rhs), rcond=None)[0]
    assert np.allclose(np.array(A) @ x, rhs)
    return x[:n], x[iB], x[iC], x[iN]

T, TB, C, N = solve(60, 20, 1.2e6, 80)
print(T, TB, C, N)
def Ncont(w, L, H, n=4000):     # (4) 多数のケーブル
    return solve(H, L / n, w * L / n, 1.0, n)[3] if n < 50 else sum(w * (L / n) * (k * L / n) / H for k in range(1, n + 1))
vals = [{'W': 1.0, 'H': 2.0, 'd': 0.7, 'k': 3, 'w': 1.3, 'L': 5.0}, {'W': 2.5, 'H': 1.1, 'd': 0.4, 'k': 2, 'w': 0.8, 'L': 2.0}]
check(__file__, [
    ('1', 'T_k', lambda s: solve(s['H'], s['d'], s['W'], 1.0)[0][int(s['k']) - 1]),
    ('1', '最も長いケーブルの張力', T[3]),
    ('2', 'N', lambda s: solve(s['H'], s['d'], s['W'], 1.0)[3]), ('2', 'N の値', N),
    ('3', 'T_B', TB), ('3', 'C', C),
    ('4', 'N', lambda s: Ncont(s['w'], s['L'], s['H'], 2_000_000)),
], vals=vals, tol=2e-6)

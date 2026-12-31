# PHY-WAV-016 中央固定の棒の縦振動・ねじれ振動（数値：棒を質点とばねの鎖に分けて固有振動数を求める）
import sys, pathlib, math
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def modes(V, L, N=2000):
    """長さ L、両端自由、中央固定の1次元波動方程式（速さ V）を N 分割した鎖の固有振動数（小さい順）"""
    h = L / N
    # 節点 0..N。中央 N/2 を固定。K u = ω^2 u（質量は端で半分）
    n = N + 1
    K = np.zeros((n, n)); M = np.full(n, h); M[0] = M[-1] = h / 2
    for j in range(N):
        K[j, j] += 1 / h; K[j + 1, j + 1] += 1 / h; K[j, j + 1] -= 1 / h; K[j + 1, j] -= 1 / h
    K *= V**2
    keep = [j for j in range(n) if j != N // 2]
    w2 = eigh(K[np.ix_(keep, keep)], np.diag(M[keep]), eigvals_only=True, subset_by_index=[0, 7])
    f = np.sqrt(w2) / (2 * math.pi)
    # 中央を固定すると左右の半分が独立に振動するので、同じ振動数が2つずつ出る（対称・反対称）→ 1つにまとめる
    assert np.allclose(f[0::2], f[1::2], rtol=1e-9)
    return f[0::2]

sets = [dict(V=3.1, L=1.7, m=1), dict(V=3.1, L=1.7, m=3), dict(V=0.8, L=0.45, m=2)]
# (2) 測定値を2つの「奇数倍の列」に分ける：全ての組み合わせを試して、ちょうど1通りだけ当てはまること
meas = [3.0, 4.8, 9.0, 14.4, 15.0]
import itertools
ok = []
for r in range(1, len(meas)):
    for A in itertools.combinations(meas, r):
        B = [x for x in meas if x not in A]
        def series(S):
            f1 = min(S); ser = [f1 * (2 * k - 1) for k in range(1, 20) if f1 * (2 * k - 1) <= 16.0 + 1e-9]
            return all(any(abs(s - x) < 1e-9 for x in S) for s in ser) and all(any(abs(s - x) < 1e-9 for s in ser) for x in S)
        if series(A) and series(B) and min(A) > min(B):
            ok.append((A, B))
print('分け方', ok); assert len(ok) == 1
fL, fT = min(ok[0][0]) * 1e3, min(ok[0][1]) * 1e3
# 鎖のモデルで基本振動数が fL, fT になる速さを数値で
vL = brentq(lambda V: modes(V, 0.50, 400)[0] - fL, 1e3, 1e4)
vT = brentq(lambda V: modes(V, 0.50, 400)[0] - fT, 1e3, 1e4)
print('v_L, v_T =', vL, vT)
# (3) 時間差から距離（数値で）
vP = 8.0; vS = vP / (vL / vT)
d = brentq(lambda d: d / vS - d / vP - 12, 1, 1e4)
check(__file__, [
    ('1', 'f_m', lambda s: (4 * modes(s['V'], s['L'], 2000)[s['m'] - 1] - modes(s['V'], s['L'], 1000)[s['m'] - 1]) / 3),   # 分割の誤差 h^2 をリチャードソン外挿で除く
    ('2', 'v_L', float(f'{vL:.1e}')), ('2', 'v_T', float(f'{vT:.1e}')),
    ('3', '震源までの距離', float(f'{d:.3g}')),
], vals=sets, tol=2e-6)

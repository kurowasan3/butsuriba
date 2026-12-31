# PHY-OPT-105：レンズの列（光線を (高さ, 傾き) で1枚ずつ追い，周期・閉じ込めの範囲・交互配置を数値で調べる）
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def run(f_list, d, y, s, N):
    """レンズ列（焦点距離の並びを繰り返す）を N 枚通る：各レンズでの高さ"""
    ys = []
    for k in range(N):
        F = f_list[k % len(f_list)]; ys.append(y)
        s = s - y / F; y = y + d * s
    return np.array(ys), s
def period(f_list, d, f=1.0):
    y0, s0 = 0.37, 0.21
    for N in range(1, 50):
        ys, _ = run(f_list, d, y0, s0, N + 1)
        # N 枚通ったあとの高さと傾きが最初と同じか
        y, s = y0, s0
        for k in range(N):
            F = f_list[k % len(f_list)]; s = s - y / F; y = y + d * s
        if abs(y - y0) < 1e-9 and abs(s - s0) < 1e-9 and N % len(f_list) == 0: return N
    return None
p2f, pf = period([1.0], 2.0), period([1.0], 1.0)
palt = period([1.0, -1.0], 1.0)
# (1) 漸化式の確認
ys, _ = run([1.3], 0.7, 0.2, 0.1, 10)
assert np.allclose(ys[2:] - 2 * ys[1:-1] + ys[:-2], -0.7 / 1.3 * ys[1:-1])
# (3) cos μ：振動の位相の進み（高さの列の固有値の偏角）
d, f, h = sp.symbols('d f h', positive=True)
def cosmu(v):
    D, F = float(v[d]), float(v[f]); M = np.array([[1, D], [0, 1]]) @ np.array([[1, 0], [-1 / F, 1]])
    lam = np.linalg.eigvals(M); return np.real(lam[0])     # |λ|=1 のとき Re λ = cos μ
def bounded(D, F=1.0):
    ys, _ = run([F], D, 0.0, 1.0, 4000); return np.abs(ys).max() < 1e3
for D in (0.3, 1.0, 2.5, 3.9, 3.99):
    assert bounded(D)
for D in (4.0, 4.1, 5.0):
    assert not bounded(D)
y4 = lambda v: run([1.0], 5.0, 0.0, float(v[h]) / 5.0, 5)[0][4]   # y_0=0, y_1=h となる傾き
vals = [{d: 1.3, f: 1.0, h: 0.7}, {d: 2.9, f: 1.6, h: 1.9}]
check(__file__, [('3', 'cosμ', cosmu), ('3', 'y_4', y4)], vals=vals, tol=1e-9,
      skip={k: '下で照合' for k in [('2', 'd=2fの枚数'), ('2', 'd=fの枚数'), ('4', '枚数')]})
# (4) Y_{j+1}+Y_{j-1}=Y_j
ys, _ = run([1.0, -1.0], 1.0, 0.3, -0.2, 40); Y = ys[0::2]
assert np.allclose(Y[2:] + Y[:-2], Y[1:-1])
check(__file__, [('2', 'd=2fの枚数', p2f), ('2', 'd=fの枚数', pf), ('4', '枚数', palt)], vals={}, tol=1e-9,
      skip={('3', 'cosμ'): '上で照合', ('3', 'y_4'): '上で照合'})

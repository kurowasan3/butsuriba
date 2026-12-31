# PHY-OPT-109 幅のあるランプによる格子の影：光る面の点ごとに直線を引き，格子を通るかを数えてスクリーンの明るさを直接計算する
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def opaque(x, p, w):          # 帯の中央が x=0
    r = np.mod(x + w / 2, p)
    return r < w
def screen(X, L, s, D, p, w, nu=1000):
    u = (np.arange(nu) + 0.5) / nu * D - D / 2
    x = u[None, :] + L / (L + s) * (X[:, None] - u[None, :])
    return np.mean(~opaque(x, p, w), axis=1)
def contrast(L, s, D, p, w):
    P = p * (L + s) / L
    X = np.linspace(0, 2 * P, 401)
    I = screen(X, L, s, D, p, w)
    return (I.max() - I.min()) / (I.max() + I.min()), I.max() / max(I.min(), 1e-12)
L_, D_, p_ = 1.0, 0.010, 0.002
# (1) 線状の光源のときの周期：影の縁の位置から
X = np.linspace(0, 0.02, 20001)
I = screen(X, L_, 0.5, 1e-7, p_, p_ / 3, nu=3)
edges = X[1:][np.diff(I) > 0.5]
assert abs(np.mean(np.diff(edges)) - p_ * 1.5) < 1e-5
# (2) 半影の幅：1 本の縁（w を大きく）での明るさが 0→1 に変わる区間
def penumbra(L, s, D):
    X = np.linspace(-0.05, 0.05, 40001)
    u = (np.arange(400) + 0.5) / 400 * D - D / 2
    x = u[None, :] + L / (L + s) * (X[:, None] - u[None, :])
    I = np.mean(x > 0, axis=1)
    part = X[(I > 1e-9) & (I < 1 - 1e-9)]
    return part.max() - part.min()
assert abs(penumbra(1.0, 0.5, 0.01) - 0.01 * 0.5 / 1.0) < 1e-4
# (4) 縞が消える s：はっきりさの極小を走査（w を変えても同じ）
ss = np.geomspace(0.05, 8, 600)
def clusters(ss, V, thr):
    idx = np.where(V < thr)[0]; groups = []
    for i in idx:
        if groups and i - groups[-1][-1] <= 3: groups[-1].append(i)
        else: groups.append([i])
    return [ss[g[int(np.argmin(V[g]))]] for g in groups]
for w in (p_ / 2, p_ / 3):
    V = np.array([contrast(L_, s, D_, p_, w)[0] for s in ss])
    ref = clusters(ss, V, 0.02)
    assert len(ref) == 4, ref
# 細かく
def zero_near(s0):
    f = lambda s: contrast(L_, s, D_, p_, p_ / 2)[0]
    grid = np.linspace(s0 * 0.97, s0 * 1.03, 61)
    return grid[np.argmin([f(g) for g in grid])]
zs = [zero_near(s) for s in ref]
# (5)(6) 比と，帯の影の中央の明るさ
def center_rel(s):
    P = p_ * (L_ + s) / L_
    X = np.linspace(0, 2 * P, 801); I = screen(X, L_, s, D_, p_, p_ / 2)
    Ic = screen(np.array([0.0]), L_, s, D_, p_, p_ / 2)[0]
    return Ic, I.max(), I.min()
Ic, mx, mn = center_rel(1.0); assert abs(Ic - mn) < 1e-3     # 暗い
Ic, mx, mn = center_rel(3 / 7); assert abs(Ic - mx) < 1e-3   # 明るい（逆転）
p, L, s, D = sp.symbols('p L s D', positive=True)
sets = [{p: 0.002, L: 1.0, s: 0.5, D: 0.01}, {p: 0.003, L: 0.8, s: 1.3, D: 0.02}]
def per(v):
    X = np.linspace(0, 0.05, 50001); I = screen(X, v[L], v[s], 1e-8, v[p], v[p] / 3, nu=1)
    e = X[1:][np.diff(I) > 0.5]; return np.mean(np.diff(e))
def window(v):   # Q から光る面の両端へ引いた直線が格子の面を切る点の距離
    u = np.array([-v[D] / 2, v[D] / 2]); x = u + v[L] / (v[L] + v[s]) * (0.0 - u); return abs(x[1] - x[0])
check(__file__, [('1', 'P', per), ('2', '幅', lambda v: penumbra(v[L], v[s], v[D])), ('3', 'W', window),
                 ('4', 's_1', zs[0]), ('4', 's_2', zs[1]), ('4', 's_3', zs[2]), ('4', 's_4', zs[3]),
                 ('5', '比', contrast(L_, 1.0, D_, p_, p_ / 2)[1]), ('6', '比', contrast(L_, 3 / 7, D_, p_, p_ / 2)[1])],
      vals=sets, tol=1e-2)

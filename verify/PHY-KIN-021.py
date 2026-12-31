# 回転しながら滑る棒：ω を細かく走査し，両端を区別しない写真（4コマ・τ=0.10 と τ'=0.040）に合う ω を総当たりで探す
import numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
data = [((0.20, 0.0), (-0.20, 0.0)), ((0.20, 0.17), (0.0, -0.17)), ((0.10, 0.17), (0.30, -0.17)), ((0.50, 0.0), (0.10, 0.0))]
def frames(w, tau, n=4, v=1.0, R=0.20, th0=0.0):
    out = []
    for k in range(n):
        c = np.array([v*k*tau, 0.0]); e = R*np.array([np.cos(th0 + w*k*tau), np.sin(th0 + w*k*tau)])
        out.append((c + e, c - e))
    return out
def match(fr, dat, tol=0.01):
    for (a, b), (p, q) in zip(fr, dat):
        p, q = np.array(p), np.array(q)
        if not ((np.linalg.norm(a - p) < tol and np.linalg.norm(b - q) < tol) or (np.linalg.norm(a - q) < tol and np.linalg.norm(b - p) < tol)):
            return False
    return True
ws = np.linspace(-100, 100, 200001)
ok1 = [w for w in ws if match(frames(w, 0.10), data)]
# 候補をまとめる（連続した区間の中央）
groups = []
for w in ok1:
    if groups and w - groups[-1][-1] < 1.5e-3: groups[-1].append(w)
    else: groups.append([w])
cands = [np.mean(g) for g in groups]; print('候補', np.round(cands, 2))
assert len(cands) == 6 and np.allclose(sorted(cands), [10*np.pi/3*k for k in (-8, -5, -2, 1, 4, 7)], atol=0.05)
# τ'=0.040：1コマごとの向きの変化が 96°（mod 180°）
def turn(w, tau):
    f = frames(w, tau, n=2); d0 = f[0][0] - f[0][1]; d1 = f[1][0] - f[1][1]
    a = (np.degrees(np.arctan2(d1[1], d1[0]) - np.arctan2(d0[1], d0[0]))) % 180
    return a
sel = [w for w in cands if abs(turn(w, 0.040) - 96) < 0.5]; print('ω', sel)
assert len(sel) == 1
w = sel[0]
# ランプの速さ：位置を数値微分して最大・最小
t = np.linspace(0, 2*np.pi/abs(w), 200001); R = 0.20
x = 1.0*t + R*np.cos(w*t); y = R*np.sin(w*t)
sp = np.hypot(np.gradient(x, t), np.gradient(y, t))[5:-5]
print(sp.max(), sp.min())
mid = [((np.array(a) + np.array(b))/2) for a, b in data]
vmid = (mid[3][0] - mid[0][0])/0.30; L = np.linalg.norm(np.subtract(*data[0]))
check(__file__, [('1', 'v', vmid), ('1', '棒の長さ', L), ('3', 'ω', w), ('4', '最大', sp.max()), ('4', '最小', sp.min())], tol=1e-2)

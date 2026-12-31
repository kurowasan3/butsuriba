# PHY-WAV-010 単スリットの一部をふさぐ（数値：開いている部分の複素振幅を細かく足し合わせる）
import sys, pathlib, math
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

N = 200000
def amp(A0, a, lam, sth, blocks=()):
    """θ方向の振幅。blocks はふさいだ区間 [(x1,x2),…]。全開・θ=0 で A0 になる規格化"""
    x = (np.arange(N) + 0.5) / N * a
    open_ = np.ones(N, bool)
    for x1, x2 in blocks:
        open_ &= ~((x >= x1) & (x < x2))
    z = np.exp(-2j * math.pi * x * sth / lam)[open_].sum() * (a / N)
    return A0 * abs(z) / a

sets = [dict(A_0=1.3, a=2.1, λ=0.37, Φ=1.9, p=0.4, b=0.55), dict(A_0=0.7, a=1.2, λ=0.5, Φ=4.4, p=0.25, b=0.9)]
def sth_of(s, Phi): return Phi * s['λ'] / (2 * math.pi * s['a'])
# (3) の振幅を p の関数として。p の最大・0 を数値で探す
def A3(s, p): a = s['a']; return amp(s['A_0'], a, s['λ'], 1.5 * s['λ'] / a, [(p, p + a / 3)])
s0 = sets[0]; a0 = s0['a']
ps = np.linspace(0, 2 * a0 / 3, 301)
vals = np.array([A3(s0, p) for p in ps])
pmax = ps[vals.argmax()]; zeros = ps[vals < 1e-3 * vals.max()]
print('pmax/a =', pmax / a0, 'max/A0 =', vals.max() / s0['A_0'], 'zeros p/a =', zeros / a0)
# (4) 位置によらない・それだけ開けたときと同じ
def A4(s, p, b): a = s['a']; return amp(s['A_0'], a, s['λ'], s['λ'] / a, [(p, p + b)])
def only(s, p, b): a = s['a']; return amp(s['A_0'], a, s['λ'], s['λ'] / a, [(0, p), (p + b, a)])
s1 = sets[1]
r = [A4(s1, p, s1['b']) for p in (0, 0.1, 0.2, s1['a'] - s1['b'])]
assert max(r) - min(r) < 1e-6 and abs(only(s1, 0.13, s1['b']) - r[0]) < 1e-6, r
# (5)(i) θ=0 ではふさぐと必ず減る
assert all(amp(1, 1, 1, 0, [(q, q + w)]) < 1 for q in (0, .3, .7) for w in (.01, .2))
# (5)(ii) 全方向で積分した強さは開いている幅に比例（sinθ を変数として積分：∫|z|^2 d(sinθ) = λ×開いている幅、の数値確認）
def power(blocks, a=1.0, lam=0.05):
    u = np.linspace(-1, 1, 4001)
    I = np.array([amp(1, a, lam, uu, blocks)**2 for uu in u[::4]])
    return np.trapezoid(I, u[::4])
P0, P1 = power([]), power([(1/3, 2/3)])
print('power ratio (middle third blocked) =', P1 / P0)
assert abs(P1 / P0 - 2/3) < 0.03
check(__file__, [
    ('1', 'A', lambda s: amp(s['A_0'], s['a'], s['λ'], sth_of(s, s['Φ']))),
    ('2', '振幅', lambda s: amp(s['A_0'], s['a'], s['λ'], 1.5 * s['λ'] / s['a'])),
    ('3', '振幅', lambda s: A3(s, s['p'])),
    ('3', '最大になる p', lambda s: pmax / a0 * s['a']),
    ('3', '最大値', lambda s: vals.max() / s0['A_0'] * s['A_0']),
    ('3', '振幅が 0 になる p', [lambda s: zeros.min() / a0 * s['a'], lambda s: zeros.max() / a0 * s['a']]),
    ('4', '振幅', lambda s: A4(s, 0.3 * (s['a'] - s['b']), s['b'])),
], vals=sets, tol=2e-6)

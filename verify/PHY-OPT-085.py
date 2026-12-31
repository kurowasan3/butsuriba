# PHY-OPT-085：光周波数コム（成分の和を数値で作って位相のずれを測る，共振条件を数値で解いて f0 を確かめる）
import numpy as np
from scipy.optimize import brentq

# (1)
T = 10.0e-9; dnu = 5.0e12; Pav = 1.0
fr = 1 / T; teeth = dnu / fr; tau = 1 / dnu; Ppk = Pav * T / tau
# (2) 成分の和 E(t) をつくり，2つ目のパルスの搬送波の位相が1つ目からどれだけずれるかを測る（小さな模型の数値）
def slip(f0, frr, fc=40.0):
    ks = np.arange(-12, 13); fk = (np.round(fc / frr) + ks) * frr + f0
    amp = np.exp(-(ks / 5.0) ** 2)
    t = np.linspace(-0.5 / frr, 1.5 / frr, 20001)
    Ec = (amp[:, None] * np.exp(2j * np.pi * fk[:, None] * t[None, :])).sum(0)   # 複素表示（実部が電場）
    E1 = Ec[t < 0.5 / frr]; E2 = Ec[t >= 0.5 / frr]
    assert np.allclose(np.abs(E1[:len(E2)]), np.abs(E2[:len(E1)]), atol=1e-9)    # 包絡線は同じ形
    peak = lambda tt: (amp * np.exp(2j * np.pi * fk * tt)).sum()                 # 包絡線の頂上（t=0, T）での搬送波の位相
    return (np.angle(peak(1 / frr)) - np.angle(peak(0.0))) % (2 * np.pi)
assert abs(slip(0.3, 1.0) - 2 * np.pi * 0.3) < 1e-6 and abs(slip(0.75, 2.0) - 2 * np.pi * 0.375) < 1e-6
f0 = brentq(lambda x: slip(x, fr / 1e8, 40.0) - 0.40 * np.pi, 1e-6, 0.9) * 1e8   # f_r を 1 にした単位で解く
# (3) 往復の包絡線と搬送波の時間差による位相のずれが 2π 変わる厚さの変化
fc, dn, c = 3.75e14, 0.050, 3.0e8
phase = lambda d: 2 * np.pi * fc * 2 * d * dn / c
dd = brentq(lambda x: phase(x) - 2 * np.pi, 0, 1e-3)
# (4) 範囲の中の整数 MHz を全部調べる
fr4, f04 = 100, 20
ok = []
for fx in range(375000235, 375000256):
    k = round((fx - f04) / fr4)
    if abs(abs(fx - (k * fr4 + f04)) - 30) < 1e-9:
        ok.append((fx, k))
assert len(ok) == 1
fx, k = ok[0]
# (5) 分散のある共振器のモードを数値で求め，f0≠0 を確かめる（n(f) を直線で与える）
La, d = 1.0, 0.005
n = lambda f: 1.5 + 2e-17 * (f - 3.75e14)
modes = [brentq(lambda f: f * (2 * La + 2 * n(f) * d) / c - m, 3e14, 4.5e14) for m in range(2500000, 2500005)]
sp = np.diff(modes)
ng = n(modes[0]) + modes[0] * 2e-17                    # n_g = n + f dn/df
fr5 = c / (2 * La + 2 * ng * d)
assert np.allclose(sp, sp[0], rtol=1e-6) and abs(sp[0] / fr5 - 1) < 1e-6
f05 = modes[0] % sp[0]
fr_ = modes[0] / sp[0] % 1
assert 0.01 < fr_ < 0.99                                   # 分散があると，モードは間隔の整数倍からずれる（f0≠0）
m0 = [brentq(lambda f: f * (2 * La + 2 * 1.5 * d) / c - m, 3e14, 4.5e14) for m in range(2500000, 2500003)]
q = m0[0] / (m0[1] - m0[0]); assert min(q % 1, 1 - q % 1) < 1e-3     # 分散がなければ f0=0
print(fr, teeth, tau, Ppk, f0, dd, fx, k, f05)
sig = lambda z, k_: float(f'{z:.{k_-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'f_r', fr), ('1', '歯の数', teeth), ('1', 'τ', tau), ('1', 'ピーク', Ppk),
                 ('2', 'Δφ', lambda s: slip(s['f_0'], s['f_r'])), ('2', 'f_0', sig(f0, 2)), ('3', '厚さの変化', sig(dd * 1e6, 2)), ('4', 'k', k)],
      vals=[{'f_0': 0.3, 'f_r': 1.0}, {'f_0': 0.45, 'f_r': 2.0}], tol=1e-6)

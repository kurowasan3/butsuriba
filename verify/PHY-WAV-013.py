# PHY-WAV-013 動く音響光学格子（数値：位相格子を通った光の場を FFT し、各次数の波数と時間変化を調べる）
import sys, pathlib, math
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def orders(lam, n, F, v, f, standing=False, eps=0.3, M=8, NT=64):
    """格子のすぐ後ろの場 E(x,t)=exp(iε・格子)e^{-i2πft} を x について FFT。戻り値: 次数 m → (空気中の sinθ, 振動数, 強さの時系列)"""
    Lam = v / F; K = 2 * math.pi / Lam
    N = 64 * M; x = np.arange(N) * (M * Lam / N)
    ts = np.arange(NT) / (NT * F) * 2   # 2 周期
    fr = np.fft.fftfreq(N, d=x[1] - x[0]) * 2 * math.pi   # 波数
    out = {}
    spec = []
    for t in ts:
        g = np.cos(K * x) * np.cos(2 * math.pi * F * t) if standing else np.cos(K * (x - v * t))
        E = np.exp(1j * eps * g)     # 共通の因子 e^{-i2πft} は外し、最後に振動数に f を足す
        spec.append(np.fft.fft(E) / N)
    spec = np.array(spec)
    for m in (-1, 0, 1):
        j = np.argmin(abs(fr - m * K))
        kx = fr[j]
        # 水中の波数 2πn/λ。x 成分は壁を通っても保存 → 空気中の sinθ = kx/(2π/λ)
        sin_water = kx / (2 * math.pi * n / lam)
        sin_air = n * sin_water
        ph = np.unwrap(np.angle(spec[:, j]))
        freq = f - np.polyfit(ts, ph, 1)[0] / (2 * math.pi)
        out[m] = (sin_air, freq, abs(spec[:, j])**2, ts)
    return out

sets = [dict(λ=0.37, n=1.33, F=2.0, v=11.0, f=500.0), dict(λ=0.21, n=1.5, F=0.7, v=3.0, f=90.0)]
O = lambda s, **k: orders(s['λ'], s['n'], s['F'], s['v'], s['f'], **k)
# 屈折率を変えても空気中の角は同じ
a1 = orders(.37, 1.0, 2., 11., 500.)[1][0]; a2 = orders(.37, 1.8, 2., 11., 500.)[1][0]
assert abs(a1 - a2) < 1e-12
# (2) 小角近似なしで v を求めても有効数字2桁で 1.5e3
v2 = brentq(lambda v: 2.0 * math.tan(math.asin(6.0e-7 * 5.0e6 / v)) - 4.0e-3, 100, 1e5)
print('v =', v2); assert abs(v2 / 1.5e3 - 1) < 1e-4
# (3) 0次と +1次を重ねた強さの振動数
def beat(s):
    o = O(s); t = o[0][3]
    # 振幅比を気にせず、位相差の進み方から
    return o[1][1] - o[0][1]
# (4) 定常波：1次の強さの時系列の主な振動数
def standing_freq(s):
    o = O(s, standing=True, NT=256); I = o[1][2]; t = o[1][3]
    I = I - I.mean(); sp = abs(np.fft.rfft(I)); fq = np.fft.rfftfreq(len(I), t[1] - t[0])
    return fq[sp.argmax()]
# (5) ブラッグ：水中で k_out = k_in + (±K, 0)、|k_out| = |k_in| となる入射の向き。振動数のずれは k の変化と格子の速度から
def bragg(s, sign):
    lam, n, F, v, f = s['λ'], s['n'], s['F'], s['v'], s['f']
    K = 2 * math.pi * F / v; k = 2 * math.pi * n / lam
    # 入射の x 成分 kx_in（sign=-1: 負）、出射 kx_in+q で q=±K。|kx_out|=|kx_in| を満たす q は -2 kx_in
    kx_in = sign * K / 2; q = -2 * kx_in
    assert abs(abs(kx_in + q) - abs(kx_in)) < 1e-12
    sin_air = n * abs(kx_in) / k
    # 動く格子の成分 e^{i q (x - v t)} を掛けると振動数は f + q v/(2π)
    return sin_air, f + q * v / (2 * math.pi)
check(__file__, [
    ('1', 'Λ', lambda s: (lambda o: 2 * math.pi / (2 * math.pi * o[1][0] / s['λ']))(O(s))),
    ('1', 'sin(θ_1)', lambda s: O(s)[1][0]),
    ('2', 'v', float(f'{v2:.1e}')),
    ('3', 'x の正の側の1次の振動数', lambda s: O(s)[1][1]),
    ('3', 'x の負の側の1次の振動数', lambda s: O(s)[-1][1]),
    ('3', '強さが変わる振動数', beat),
    ('4', '明るさが変化する振動数', standing_freq),
    ('5', 'sin(θ_B)', lambda s: bragg(s, -1)[0]),
    ('5', 'x 成分が負のときの振動数', lambda s: bragg(s, -1)[1]),
    ('5', 'x 成分が正のときの振動数', lambda s: bragg(s, +1)[1]),
], vals=sets, tol=1e-6)

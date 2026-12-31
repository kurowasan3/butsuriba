# PHY-OPT-065：3層の平板光導波路の到着時刻（光線を区間ごとに追跡して時間を足す）
import numpy as np, sympy as sp

n1, n2, n3 = 1.30, 1.22, 1.20
a = 1.0; d = 1.1 * a
c = 3.00e8; L = 1.00e3


def trace(theta1, Lz):
    """中央の層で z 軸と theta1 をなす光線を，屈折の法則（法線からの角）で層ごとに追い，z 方向に Lz 進む時間（単位 a）"""
    i1 = np.pi / 2 - theta1                       # 境界の法線となす角
    z = t = 0.0
    while True:
        # 中央の層を横切る（厚さ 2a）
        dz = 2 * a * np.tan(i1); path = 2 * a / np.cos(i1)
        if z + dz >= Lz:
            return t + (Lz - z) / dz * path * n1
        z += dz; t += path * n1
        s2 = n1 * np.sin(i1) / n2
        if s2 >= 1:                                # 全反射：中央の層だけを進む
            continue
        i2 = np.arcsin(s2)
        assert n2 * np.sin(i2) / n3 >= 1 - 1e-12  # 外側の境界で全反射
        dz = 2 * d * np.tan(i2); path = 2 * d / np.cos(i2)
        if z + dz >= Lz:
            return t + (Lz - z) / dz * path * n2
        z += dz; t += path * n2


Lz = 2.0e5                                         # 何周期も含む長さ（a 単位）
time = lambda b: trace(np.arccos(b / n1), Lz) / Lz * L / c   # 実際の L に換算
# (1) 範囲：外へ出ない β≥n3，n2 の層に入る β<n2
lo, hi = n3 / n1, n2 / n1
# (2) 中央だけ：β=n2 ちょうど上
TA = time(n2 + 1e-12)
# (3) β=n3
th1 = np.arccos(n3 / n1); i2 = np.arcsin(n1 * np.sin(np.pi / 2 - th1) / n2)
z1 = 2 * a * np.tan(np.pi / 2 - th1); z2 = 2 * d * np.tan(i2)
TB = time(n3); T0 = n1 * L / c
# (4) 極限と広がり（β を細かく走査）
bs = np.concatenate([np.linspace(n3, n2 - 1e-9, 400), np.linspace(n2, n1, 200)])
Ts = np.array([time(b) for b in bs])
lim = time(n2 - 1e-10)
dT = Ts.max() - Ts.min()
dT2 = n1 ** 2 / n3 * L / c - n1 * L / c
print('T0', T0, 'TA', TA, 'TB', TB, 'lim', lim, n2 * L / c, 'dT', dT, 'dT2', dT2)
assert abs(lim - n2 * L / c) < 2e-3 * lim
assert np.all(np.diff(Ts[:400]) < 0)               # n3≤β<n2 では β とともに減る

sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Tconf = lambda s: trace(np.arccos(s['β'] / n1), 1e4) / 1e4 * s['L'] / s['c']   # 中央だけを進む光線を追跡（n_1=1.30）
check(__file__, [('1', '下限', sp.Rational(12, 13)), ('1', '上限', sp.Rational(61, 65)),
                 ('2', 'T', Tconf),
                 ('2', 'T_A', sig(TA, 3)), ('3', '中央の層', lambda s: z1 * s['a']), ('3', 'n_2の層', lambda s: z2 * s['a']),
                 ('3', 'T_B', sig(TB, 3)), ('3', '差', sig(T0 - TB, 2)),
                 ('4', '極限', lambda s: s['n_2'] * s['L'] / s['c'] * lim / (n2 * L / c)), ('4', 'ΔT', sig(dT, 2)), ('4', 'ΔT′', sig(dT2, 2))],
      vals=[{'n_1': 1.3, 'n_2': 1.22, 'L': 2.0, 'c': 3.0, 'β': 1.25, 'a': 1.7}, {'n_1': 1.3, 'n_2': 0.9, 'L': 5.0, 'c': 1.3, 'β': 1.27, 'a': 0.4}], tol=2e-3)

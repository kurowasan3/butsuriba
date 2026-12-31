# PHY-OPT-106：凹面鏡と電球（電球の各点から鏡の各点へ向かう光線を多数追い，壁の上で光が当たる範囲を数値で求める）
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def spot(f, D, L, a, s=0.0, n=301):
    """電球（鏡の前方 a，直径 s）から出て鏡（直径 D，近軸）で反射した光の壁（鏡から L）での範囲の直径"""
    yl = np.linspace(-s / 2, s / 2, n if s > 0 else 1)[:, None]; ym = np.linspace(-D / 2, D / 2, n)[None, :]
    slope_in = (ym - yl) / a                 # 電球→鏡（鏡へ向かう向きを正とした座標）
    slope_out = slope_in - ym / f              # 凹面鏡：焦点距離 f の薄いレンズと同じく傾きを -y/f 変える（向きを折り返した座標）
    yw = ym + slope_out * L
    return yw.max() - yw.min()
f, D, L, de, s_ = sp.symbols('f D L δ s', positive=True)
vals = [{f: 1.0, D: 0.4, L: 1.0e4, de: 1.0e-4, s_: 1e-3}, {f: 2.0, D: 0.3, L: 3.0e4, de: 2.0e-4, s_: 3e-3}]
def virt(v):   # 虚像の位置：電球を f-δ に置き，反射光を逆にのばして光軸と交わる点
    F, dd = float(v[f]), float(v[de]); a = F - dd; ym = 1e-3
    so = ym / a - ym / F                     # 光軸上の電球から高さ ym の点へ
    z = -ym / so; assert z < 0                # y = ym + so*z が 0 になる z が負（鏡の後方の虚像）
    return -z
fs2 = lambda v: spot(float(v[f]), float(v[D]), float(v[L]), float(v[f]) - float(v[de]))
fs4 = lambda v: spot(float(v[f]), float(v[D]), float(v[L]), float(v[f]), float(v[s_]))
check(__file__, [('2', '距離', virt), ('2', '直径', fs2), ('4', '直径', fs4)], vals=vals, tol=3e-4,
      skip={k: '下で照合' for k in [('1', '直径'), ('2', '値'), ('3', '直径'), ('4', '値')]})
F0, D0, L0 = 0.10, 0.040, 10.0
check(__file__, [('1', '直径', spot(F0, D0, L0, F0) * 100), ('2', '値', spot(F0, D0, L0, F0 - 1e-3) * 100),
                 ('3', '直径', spot(F0, D0, L0, F0 + 1e-3, 2e-3) * 100), ('4', '値', spot(F0, D0, L0, F0, 2e-3) * 100)],
      vals={}, tol=1.5e-2, skip={('2', '距離'): '上で照合', ('2', '直径'): '上で照合', ('4', '直径'): '上で照合'})
assert spot(F0, D0, L0, F0 + 1e-3) * 100 < 0.1      # (3) 点電球なら壁の上でほぼ1点
# (5) 広がりの角 × 鏡の直径は f, D を相似に大きくしても一定
for k in (1, 2, 5):
    ang = (spot(F0 * k, D0 * k, 1e4, F0 * k, 2e-3) - D0 * k) / 1e4
    assert abs(ang * D0 * k - 2e-3 * D0 / F0) < 1e-6

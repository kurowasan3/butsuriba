# PHY-OPT-086：二焦点レンズのカメラ（光線を1本ずつ追って，センサー上の到達点からぼけの大きさを求める）
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def land(r, src, P, b):
    """光軸から r の点でレンズに入る光線のセンサー上の高さ（src=None は平行光，src=a は軸上の点光源）"""
    slope = 0.0 if src is None else r / src     # 入射の傾き（光軸から離れる向き正）
    slope -= P * r                              # 薄いレンズで傾きが -P r 変わる
    return r + slope * b

def blur(aval, Dv, D1v, bv, src):
    PA = 1 / bv; PB = 1 / aval + 1 / bv
    rB = np.linspace(D1v / 2, Dv / 2, 401); rA = np.linspace(0, D1v / 2, 401)
    yB = np.abs([land(r, src, PB, bv) for r in rB]); yA = np.abs([land(r, src, PA, bv) for r in rA])
    return PA, PB, yA, yB

D, D1, b, a = 3.0e-3, 2.0e-3, 5.0e-3, 0.25
PA, PB, yA, yB = blur(a, D, D1, b, None)            # 無限遠
assert yA.max() < 1e-15
inner, outer = 2 * yB.min(), 2 * yB.max()
PA2, PB2, yA2, yB2 = blur(a, D, D1, b, a)           # 25 cm
assert yB2.max() < 1e-12
disk = 2 * yA2.max()
th = 1.2 * 0.50e-6 / D1
# 文字式：別の値の組で光線を追って比べる
Ds, D1s, bs, as_ = sp.symbols('D D_1 b a', positive=True)
def f_inner(s): return 2 * blur(float(s[as_]), float(s[Ds]), float(s[D1s]), float(s[bs]), None)[3].min()
def f_outer(s): return 2 * blur(float(s[as_]), float(s[Ds]), float(s[D1s]), float(s[bs]), None)[3].max()
def f_disk(s): return 2 * blur(float(s[as_]), float(s[Ds]), float(s[D1s]), float(s[bs]), float(s[as_]))[2].max()
vals = [{Ds: 3.1, D1s: 1.7, bs: 0.6, as_: 4.3}, {Ds: 5.0, D1s: 2.2, bs: 1.3, as_: 2.9}]
check(__file__, [('2', '内径', f_inner), ('2', '外径', f_outer), ('3', '直径', f_disk)], vals=vals, tol=1e-6,
      skip={k: '下で照合' for k in [('1', 'P_A（1/m）'), ('1', '差（1/m）'), ('2', '内径の値'), ('2', '外径の値'), ('2', '割合'), ('3', '値'), ('3', '割合'),
                                    ('4', 'θ_min'), ('4', '間隔'), ('4', 'センサー上')]})
check(__file__, [('1', 'P_A（1/m）', PA), ('1', '差（1/m）', PB - PA), ('2', '内径の値', inner * 1e3), ('2', '外径の値', outer * 1e3),
                 ('2', '割合', (D1 / D) ** 2), ('3', '値', disk * 1e3), ('3', '割合', 1 - (D1 / D) ** 2),
                 ('4', 'θ_min', th), ('4', '間隔', th * 10 * 1e3), ('4', 'センサー上', th * b * 1e6)],
      vals={}, tol=1e-3, skip={('2', '内径'): '上で照合', ('2', '外径'): '上で照合', ('3', '直径'): '上で照合'})
# (5) 物体側で見分けられる間隔は b によらない：b を変えて像の間隔とぼけの比が一定
for bb in (5e-3, 1e-2, 2e-2):
    sep_img = 3.0e-3 / 10 * bb; spread = th * bb
    assert abs(sep_img / spread - 1) < 1e-12

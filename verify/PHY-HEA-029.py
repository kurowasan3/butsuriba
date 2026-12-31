# 複層ガラス：ガラス面の温度を未知数とする節点方程式（各面での熱の出入りのつり合い）を解いて熱流を求める
import numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

hi, ho, Tin, Tout = 7.5, 30.0, 20.0, 0.0
def single():
    # 1 枚：面の温度 T（両面同温）で hi(Tin-T) = ho(T-Tout)
    T = (hi * Tin + ho * Tout) / (hi + ho); return hi * (Tin - T)
def double(k, d, e1, e2):
    g = (k / d if d else 0.0) + 5.0 / (1 / e1 + 1 / e2 - 1)
    # 未知数 T1（室内側ガラス），T2（屋外側ガラス）
    A = np.array([[hi + g, -g], [-g, g + ho]]); b = np.array([hi * Tin, ho * Tout])
    T1, T2 = np.linalg.solve(A, b)
    q = hi * (Tin - T1); assert abs(q - ho * (T2 - Tout)) < 1e-9
    rad = 5.0 / (1 / e1 + 1 / e2 - 1) * (T1 - T2)
    return q, rad / q
q1 = single(); q2, fr = double(0.025, 0.010, 0.8, 0.8); q3, _ = double(0.017, 0.010, 0.1, 0.8)
q4, _ = double(0.0, 0, 0.1, 0.8); q5, _ = double(0.025, 1e9, 0.8, 0.8)
print(q1, q2, fr, q3, q4, q5)
r = lambda x: float(f'{x:.2g}')
check(__file__, [('1', '仕事率', q1), ('2', '仕事率', r(q2)), ('2', '割合', r(fr)), ('3', '仕事率', r(q3)), ('4', '仕事率', r(q4)), ('5', '仕事率', r(q5))])

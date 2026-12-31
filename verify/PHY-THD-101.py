# 積乱雲の熱機関：温度で一様に凝結する熱から効率 1-T2/T で取り出す仕事を数値積分（quad）で求める
import numpy as np
from scipy.integrate import quad
T1, T2, w, L, g, H = 300.0, 225.0, 16e-3, 2.5e6, 9.8, 1.0e4
Q = w*L
W1 = (1 - T2/T1)*Q; v1 = np.sqrt(2*W1)
W2 = quad(lambda T: (1 - T2/T)*Q/(T1 - T2), T2, T1)[0]; v2 = np.sqrt(2*W2)
Wl = w*g*H
print(Q, W1, v1, W2, v2, Wl, Wl/W2)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Q', Q), ('2', 'W_1', W1), ('2', 'v_1', v1), ('3', 'W_2', W2), ('3', 'v_2', v2),
                 ('4', '仕事', Wl), ('4', '割合', Wl/W2)], tol=5e-2)

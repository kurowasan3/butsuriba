# 新作（2026-12-31）：噴出の速さが段ごとに異なる2段式ロケット
# 燃料を細かく分けて1つずつ噴出する（各回で運動量保存）数値計算で確かめる
import numpy as np
from scipy.optimize import brentq
def burn(M, fuel, u, n=200000):
    dm = fuel/n; v = 0.0
    for _ in range(n):            # M v = (M-dm)(v+dv) + dm(v+dv-u) → dv = u dm / M
        v += u*dm/M; M -= dm
    return v
def final(m, w, F, drop=True):
    v1 = burn(8*m+F, F, w)
    v2 = burn(6*m if drop else 8*m, 4*m, 2*w)
    return v1+v2, v2
m0, w0 = 1.0, 1.0
V3, dV2 = final(m0, w0, 24*m0); V5, _ = final(m0, w0, 24*m0, drop=False)
# 目標の速さ V に必要な全質量（燃料 F を探す）
def Mall(m, w, V): return 8*m + brentq(lambda F: final(m, w, F)[0]-V, 0, 1e5*m)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Δv', lambda V: V['u']*V['μ']/V['M']),
  ('2', 'ΔV_2', lambda V: V['w']*dV2), ('3', 'V', lambda V: V['w']*V3), ('3', 'Vの値', 2.0*V3),
  ('4', 'M_all', lambda V: V['m']*Mall(1.0, 1.0, V['V']/V['w'])), ('4', '倍率', Mall(1.0, 2.0, 8.0)),
  ('5', '差', lambda V: V['w']*(V3-V5)), ('5', '差の値', 2.0*(V3-V5))],
  vals=[{'m': 1.0, 'w': 1.0, 'V': 3.0, 'u': 2.0, 'μ': 0.1, 'M': 3.0}, {'m': 2.5, 'w': 1.7, 'V': 6.1, 'u': 1.2, 'μ': 0.3, 'M': 7.0}], tol=2e-3)

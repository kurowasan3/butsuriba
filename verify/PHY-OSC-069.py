# 新作（2026-12-31）：分子の振動のばねモデル（固有値計算で角振動数を確かめる）
import numpy as np
def modes(masses, k):
    n = len(masses); Kmat = np.zeros((n, n))
    for i in range(n-1):
        Kmat[i, i] += k; Kmat[i+1, i+1] += k; Kmat[i, i+1] -= k; Kmat[i+1, i] -= k
    Mi = np.diag(1/np.sqrt(masses)); w2, vec = np.linalg.eigh(Mi@Kmat@Mi)
    return np.sqrt(np.clip(w2, 0, None)), Mi@vec
def diatomic(m1, m2, k):
    w, v = modes(np.array([m1, m2]), k); return w[-1], abs(v[0, -1]/v[1, -1])
def triatomic(m, M, k):
    w, v = modes(np.array([m, M, m]), k)
    # 対称伸縮：C の成分が 0 のもの
    iS = [i for i in range(3) if abs(v[1, i]) < 1e-9 and w[i] > 1e-6][0]
    iA = [i for i in range(3) if i != iS and w[i] > 1e-6][0]
    return w[iS], w[iA], abs(v[1, iA]/v[0, iA])
nuH2 = 1.32e14
wH2 = diatomic(1, 1, 1)[0]
nuHD = nuH2*diatomic(1, 2, 1)[0]/wH2; nuD2 = nuH2*diatomic(2, 2, 1)[0]/wH2
# (5) C を取り除いて k/2 のばねでつなぐと対称伸縮と同じ
assert abs(diatomic(16, 16, 0.5)[0] - triatomic(16, 12, 1.0)[0]) < 1e-12
assert abs(triatomic(16, 13, 1)[0] - triatomic(16, 12, 1)[0]) < 1e-12 and triatomic(16, 13, 1)[1] < triatomic(16, 12, 1)[1]
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cs = [{'m_1': 1.3, 'm_2': 0.4, 'k': 2.2, 'm': 1.6, 'M': 1.2}, {'m_1': 0.7, 'm_2': 3.1, 'k': 0.9, 'm': 2.0, 'M': 5.0}]
check(__file__, [('1', 'ω', lambda V: diatomic(V['m_1'], V['m_2'], V['k'])[0]), ('1', '振幅の比', lambda V: diatomic(V['m_1'], V['m_2'], V['k'])[1]),
  ('2', 'HDの振動数', nuHD), ('2', 'D2の振動数', nuD2),
  ('3', 'ω_s', lambda V: triatomic(V['m'], V['M'], V['k'])[0]), ('3', 'ω_a', lambda V: triatomic(V['m'], V['M'], V['k'])[1]),
  ('4', 'ω_a/ω_s', triatomic(16, 12, 1)[1]/triatomic(16, 12, 1)[0]), ('4', '振幅の比', triatomic(16, 12, 1)[2]),
  ('5', 'ばね定数', lambda V: V['k']*0.5)], vals=cs, tol=5e-3)

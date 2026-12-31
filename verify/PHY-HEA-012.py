# 2 層大気：各放射源から出た赤外線を層ごとに吸収・素通りさせて追跡し（光線追跡），
# 熱容量をもたせた時間発展で定常状態まで緩和させて温度を求める（解説の連立方程式とは別の道筋）
import numpy as np
def absorbed(xs, eps):
    """xs[0]=地表, xs[1..]=層（下から）の σT^4。各要素が単位時間に吸収する量と宇宙へ出る量"""
    n = len(xs); A = np.zeros(n); out = 0.0
    emits = [(0, +1, xs[0])] + [(i, d, eps[i-1]*xs[i]) for i in range(1, n) for d in (+1, -1)]
    for src, d, P in emits:
        k = src + d
        while P > 0:
            if k >= n: out += P; break
            if k == 0: A[0] += P; break
            A[k] += eps[k-1]*P; P *= 1 - eps[k-1]; k += d
    return A, out
def steady(eps, F=1.0):
    n = len(eps) + 1; x = np.ones(n)
    for it in range(400000):
        A, out = absorbed(x, eps)
        emit = np.array([x[0]] + [2*eps[i-1]*x[i] for i in range(1, n)])
        A[0] += F
        x += 0.05*(A - emit)
        if np.abs(A - emit).max() < 1e-13: break
    return x, out
sets = [{'ε': 0.3, 'T_e': 255.0}, {'ε': 0.85, 'T_e': 210.0}]
def T(s, nl, idx):
    x, out = steady([s['ε']]*nl); assert abs(out - 1) < 1e-9
    return (x[idx])**0.25*s['T_e']
x1, _ = steady([1.0, 1.0]); xh, _ = steady([0.5, 0.5]); xo, _ = steady([0.75])
print(x1, xh, xo)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'T_s', lambda s: T(s, 1, 0)), ('1', 'T_a', lambda s: T(s, 1, 1)),
  ('2', 'T_s', lambda s: x1[0]**0.25*s['T_e']), ('2', 'T_1', lambda s: x1[1]**0.25*s['T_e']), ('2', 'T_2', lambda s: x1[2]**0.25*s['T_e']),
  ('3', 'T_s', lambda s: T(s, 2, 0)), ('3', 'T_1', lambda s: T(s, 2, 1)), ('3', 'T_2', lambda s: T(s, 2, 2)),
  ('4', '比', xh[0]/xo[0]),
], vals=sets, tol=1e-8, skip={('2', 'T_sの値'): '下で丸めた値と照合', ('4', 'T_sの値'): '下で丸めた値と照合'})
check(__file__, [('2', 'T_sの値', x1[0]**0.25*255), ('4', 'T_sの値', xh[0]**0.25*255)], vals=sets[:1], tol=1.5e-2,
      skip={k: '上で照合' for k in [('1', 'T_s'), ('1', 'T_a'), ('2', 'T_s'), ('2', 'T_1'), ('2', 'T_2'), ('3', 'T_s'), ('3', 'T_1'), ('3', 'T_2'), ('4', '比')]})

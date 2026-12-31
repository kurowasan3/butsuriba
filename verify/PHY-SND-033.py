# PHY-SND-033 干渉管：表のデータを最小二乗で直線にあてはめ（極小の位置 x と m の関係），音速と d0 を求める．
# 式の欄は，2 つの正弦波を数値で重ね合わせて極小の位置を探して照合する
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import minimize_scalar
from anscheck import check

data = {1000: [6.6, 23.7, 40.9], 1500: [3.7, 15.1, 26.6, 38.0], 2000: [2.3, 10.9, 19.4, 28.0, 36.6],
        2500: [1.4, 8.3, 15.2, 22.0, 28.9, 35.7, 42.6]}
# 全データを x = (V/(4f))(2m+1) - d0/2 に同時にあてはめる（m は 0 から）
rows, ys = [], []
for f, xs in data.items():
    for m, x in enumerate(xs):
        rows.append([(2 * m + 1) / (4 * f), -0.5]); ys.append(x / 100)
(Vfit, d0fit), *_ = np.linalg.lstsq(np.array(rows), np.array(ys), rcond=None)
res = np.array(ys) - np.array(rows) @ np.array([Vfit, d0fit])
assert np.max(np.abs(res)) < 0.0006
# m を 1 ずらすとあてはまりが悪くなる（m=0 の確認）
for shift in (1, 2):
    r2, y2 = [], []
    for f, xs in data.items():
        for m, x in enumerate(xs):
            r2.append([(2 * (m + shift) + 1) / (4 * f), -0.5]); y2.append(x / 100)
    sol2, *_ = np.linalg.lstsq(np.array(r2), np.array(y2), rcond=None)
    assert np.max(np.abs(np.array(y2) - np.array(r2) @ sol2)) > 0.005
print('V =', Vfit, 'd0 =', d0fit)

def intensity(x, lam, d0):
    t = np.linspace(0, 1, 400, endpoint=False)
    s = np.sin(2 * np.pi * t) + np.sin(2 * np.pi * t - 2 * np.pi * (2 * x + d0) / lam)
    return np.mean(s ** 2)
def minimum(m, lam, d0):
    guess = ((m + 0.5) * lam - d0) / 2
    r = minimize_scalar(lambda x: intensity(x, lam, d0), bounds=(guess - lam / 8, guess + lam / 8), method='bounded', options={'xatol': 1e-12})
    return r.x
sets = [{'m': 0, 'λ': 0.343, 'd_0': 0.04}, {'m': 2, 'λ': 0.21, 'd_0': 0.013}]
check(__file__, [('1', 'x', lambda s: minimum(s['m'], s['λ'], s['d_0'])),
                 ('1', '間隔', lambda s: minimum(s['m'] + 1, s['λ'], s['d_0']) - minimum(s['m'], s['λ'], s['d_0']))],
      vals=sets, tol=1e-5, skip={('2', 'V'): '下で照合', ('3', 'd_0'): '下で照合', ('4', 'V'): '下で照合'})
check(__file__, [('2', 'V', Vfit), ('3', 'd_0', d0fit * 100), ('4', 'V', 1000 * 4 * 0.066)], vals={}, tol=5e-3,
      skip={('1', 'x'): '上で照合', ('1', '間隔'): '上で照合'})

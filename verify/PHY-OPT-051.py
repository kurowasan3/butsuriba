# PHY-OPT-051 海面での反射と偏波：直接波と反射波を複素振幅で重ね，仰角を細かく動かして極大を数え，ブルースター角・極大の位置・強さの比を数値で求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from anscheck import check

h, lam, n = 50.0, 0.50, 7.0
def GH(a, n=n):
    r = np.sqrt(n**2 - np.cos(a)**2); return (np.sin(a) - r) / (np.sin(a) + r)
def GV(a, n=n):
    r = np.sqrt(n**2 - np.cos(a)**2); return (n**2 * np.sin(a) - r) / (n**2 * np.sin(a) + r)
def I(a, G):
    # 鏡像の点（海面下 h）とアンテナの経路差を，平行光線の到着位相の差として直接計算
    ant = np.array([0.0, h]); img = np.array([0.0, -h]); k = 2 * np.pi / lam
    u = np.array([-np.cos(a), -np.sin(a)])          # 電波の進む向き
    ph = k * (np.dot(ant, u) - np.dot(img, u))
    return abs(1 + G(a) * np.exp(-1j * ph)) ** 2
# (1) 経路差（式）と極大の回数
amax = np.arcsin(np.sqrt(2) / 10)
al = np.linspace(1e-6, amax, 400001)
IH = np.array([I(a, GH) for a in al[::1]]) if False else None
k = 2 * np.pi / lam
ph = k * 2 * h * np.sin(al)
IHv = np.abs(1 + GH(al) * np.exp(-1j * ph)) ** 2
peaks = np.sum((IHv[1:-1] > IHv[:-2]) & (IHv[1:-1] > IHv[2:]))
assert abs(I(0.1, GH) - IHv[np.searchsorted(al, 0.1)]) < 1e-2
assert np.all(GH(al) < 0)
# (2) ブルースター角
aB = brentq(GV, 1e-6, 1.0)
assert GV(aB - 0.01) < 0 < GV(aB + 0.01)
# (3) αB を過ぎて最初の垂直偏波の極大
a2 = np.linspace(aB, aB + 0.02, 200001)
IV = np.abs(1 + GV(a2) * np.exp(-1j * k * 2 * h * np.sin(a2))) ** 2
i = np.argmax((IV[1:-1] > IV[:-2]) & (IV[1:-1] > IV[2:])) + 1
a_first = a2[i]
IH2 = np.abs(1 + GH(a_first) * np.exp(-1j * k * 2 * h * np.sin(a_first))) ** 2

assert IH2 < 0.05   # 水平偏波はそこでほぼ極小（Γ_V の変化でわずかにずれる）
# (4) αB 付近の水平偏波の極大／極小
a3 = np.linspace(aB - 0.004, aB + 0.004, 400001)
IH3 = np.abs(1 + GH(a3) * np.exp(-1j * k * 2 * h * np.sin(a3))) ** 2
phis = np.linspace(0, 2 * np.pi, 100001)
Ifix = np.abs(1 + GH(aB) * np.exp(1j * phis)) ** 2   # α_B で Γ_H を固定し，位相差だけを動かす
mx = Ifix.max(); mn = Ifix.min()
assert abs(IH3.max() / IH3.min() / (mx / mn) - 1) < 0.05
print('極大の回数', peaks, 'sinαB', np.sin(aB), '最初の極大', np.sin(a_first), '比', mx / mn)
check(__file__, [('1', '経路差', lambda s: lam * (np.angle(np.exp(1j * 0)) + 0) + 0 if False else 2 * s['h'] * np.sin(s['α'])),
                 ('2', 'sinα_B', lambda s: np.sin(brentq(lambda a: GV(a, s['n']), 1e-6, 1.5)))],
      vals=[{'h': 50.0, 'α': 0.3, 'n': 7.0}, {'h': 12.0, 'α': 0.7, 'n': 3.0}], tol=1e-6,
      skip={('1', '回数'): '下で照合', ('2', '値'): '下で照合', ('3', 'sinα'): '下で照合', ('4', '式'): '下で照合', ('4', '値'): '下で照合'})
check(__file__, [('1', '回数', peaks), ('2', '値', np.sin(aB)), ('3', 'sinα', np.sin(a_first)), ('4', '式', lambda s: GH(aB) and ((1 - GH(brentq(lambda a: GV(a, s['n']), 1e-6, 1.5), s['n'])) / (1 + GH(brentq(lambda a: GV(a, s['n']), 1e-6, 1.5), s['n']))) ** 2),
                 ('4', '値', mx / mn)], vals=[{'n': 7.0}, {'n': 2.5}], tol=2e-3,
      skip={('1', '経路差'): '上で照合', ('2', 'sinα_B'): '上で照合'})

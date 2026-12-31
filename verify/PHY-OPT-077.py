# PHY-OPT-077：カメラのぼけ（レンズの式で像の位置を正確に求め，相似でぼけを計算して数値で解く）
import numpy as np
from scipy.optimize import brentq, fsolve, minimize_scalar


def blur(f, F, a, x):
    b = 1 / (1 / f - 1 / a); bx = 1 / (1 / f - 1 / x)
    return (f / F) * abs(b - bx) / bx


c = 30e-6
# (2) 近い端 2.0 m・遠い端 6.0 m で ぼけ = c となる a, f を連立で解く
def eqs(p):
    a, f = p
    return [blur(f, 8, a, 2.0) - c, blur(f, 8, a, 6.0) - c]
a2, f2 = fsolve(eqs, [3.0, 0.04])
# (3) F=4 の範囲（近似のない式で）
near3 = brentq(lambda x: blur(f2, 4, a2, x) - c, 0.5, a2); far3 = brentq(lambda x: blur(f2, 4, a2, x) - c, a2, 100)
# (4)
lam = 0.60e-6
F4 = brentq(lambda F: 2.5 * lam * F - c, 1, 100)
# (5) 和が c 以下の 1/x の幅を F について最大化
def width(F, a=3.0, f=f2):
    g = lambda x: blur(f, F, a, x) + 2.5 * lam * F - c
    if 2.5 * lam * F >= c:
        return 0, None, None
    n_ = brentq(g, 0.3, a); fa = brentq(g, a, 1e4)
    return 1 / n_ - 1 / fa, n_, fa
res = minimize_scalar(lambda F: -width(F)[0], bounds=(2, 19.9), method='bounded', options={'xatol': 1e-8})
Fopt = res.x; _, n5, f5 = width(Fopt)
print(a2, f2, near3, far3, F4, Fopt, n5, f5)
sig = lambda z, k: float(f'{z:.{k-1}e}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
V = [{'f': 0.05, 'F': 2.8, 'a': 4.0, 'x': 9.0}, {'f': 0.02, 'F': 11.0, 'a': 1.5, 'x': 2.3}]
check(__file__, [('1', 'ε', lambda s: blur(s['f'], s['F'], s['a'], s['x'])),
                 ('2', 'a', sig(a2, 2)), ('2', 'f', sig(f2, 2)), ('3', '最も近い距離', sig(near3, 2)), ('3', '最も遠い距離', sig(far3, 2)),
                 ('4', 'F値', round(F4, 6)), ('5', 'F値', sig(Fopt, 2)), ('5', '最も近い距離', sig(n5, 2)), ('5', '最も遠い距離', sig(f5, 2))],
      vals=V, tol=2e-2)

# PHY-OPT-116 虹屈折計：円の液滴の中で光線をベクトルで追跡し，出ていく向きの最大値を入射角について数値で探す
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar
from anscheck import check
def refract(d, nrm, n1, n2):
    c = -nrm @ d; r = n1 / n2; k = 1 - r * r * (1 - c * c)
    return r * d + (r * c - np.sqrt(k)) * nrm
def theta(i, n):
    d = np.array([1.0, 0.0]); b = np.sin(i)                 # 単位円，衝突パラメータ b
    p = np.array([-np.sqrt(1 - b * b), b])
    d = refract(d, p, 1.0, n)
    t = -2 * (p @ d); p = p + t * d                          # 円の内面に達する点
    d = d - 2 * (d @ p) * p                                  # 反射
    t = -2 * (p @ d); p = p + t * d
    d = refract(d, -p, n, 1.0)
    return np.arccos(np.clip(d @ np.array([-1.0, 0.0]), -1, 1))
def rmax(n):
    res = minimize_scalar(lambda i: -theta(i, n), bounds=(0.3, 1.5), method='bounded', options={'xatol': 1e-12})
    return res.x, -res.fun
# (1) θ=4r-2i
for i in (0.3, 0.8, 1.2):
    r = np.arcsin(np.sin(i) / 1.33); assert abs(theta(i, 1.33) - (4 * r - 2 * i)) < 1e-12
n3 = brent = None
from scipy.optimize import brentq
n3 = brentq(lambda n: rmax(n)[0] - np.pi / 3, 1.2, 1.5)
thR = np.degrees(rmax(n3)[1])
dn = -1.0e-3
dth = rmax(n3 + dn)[1] - rmax(n3)[1]
dT = 1.0e-4 / (abs(dth) / 5.0)
i, r, n, Dn, iR = sp.symbols('i r n Delta i_R', positive=True)
sets = [{i: 0.7, r: 0.5, n: 1.33, Dn: 1e-6, iR: 0}, {i: 1.0, r: 0.6, n: 1.45, Dn: 2e-6, iR: 0}]
for v in sets: v[iR] = rmax(v[n])[0]
check(__file__, [('1', 'θ', lambda v: 4 * v[r] - 2 * v[i]),   # (1) は上で光線追跡と照合ずみ
                 ('2', 'cos(i_R)', lambda v: np.cos(rmax(v[n])[0])), ('3', 'n', n3), ('3', 'θ_R', thR),
                 # 採点器は「Δn」を Δ と n の積として読むので，屈折率の差は Δ·n として与える
                 ('4', 'Δθ_R', lambda v: rmax(v[n] + v[Dn] * v[n])[1] - rmax(v[n])[1]),
                 ('5', 'Δθ_R', dth), ('5', '温度の差', dT)],
      vals=sets, tol=1e-2)

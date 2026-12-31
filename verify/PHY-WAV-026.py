# 核の表面での反射：反射点の角度 φ を動かして経路長 |EC|+|CS| の停留点（フェルマーの原理）を数値で探す．
# Δ_m は弦と中心の距離 = r となる角を二分法で．(4) は 2 つの観測値から r, v を数値で解く
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar, brentq, fsolve
R, r, v, D = sp.symbols('R r v Delta', positive=True)
pt = lambda rad, ang: np.array([rad*np.sin(ang), rad*np.cos(ang)])


def tc(sv):
    Rv, rv, vv, Dv = (float(sv[k]) for k in (R, r, v, D))
    E, S = pt(Rv, 0.0), pt(Rv, Dv)
    L = lambda ph: np.linalg.norm(E - pt(rv, ph)) + np.linalg.norm(S - pt(rv, ph))
    res = minimize_scalar(L, bounds=(0, Dv), method='bounded', options={'xatol': 1e-12})
    return res.fun/vv


def tp(sv):
    Rv, vv, Dv = (float(sv[k]) for k in (R, v, D))
    return np.linalg.norm(pt(Rv, 0) - pt(Rv, Dv))/vv


def cosm(sv):
    Rv, rv = float(sv[R]), float(sv[r])
    cr = lambda a, b: a[0]*b[1] - a[1]*b[0]
    dist = lambda Dv: abs(cr(pt(Rv, Dv) - pt(Rv, 0), -pt(Rv, 0)))/np.linalg.norm(pt(Rv, Dv) - pt(Rv, 0))
    Dm = brentq(lambda Dv: dist(Dv) - rv, 1e-6, np.pi - 1e-9)
    return np.cos(Dm/2)


vals = [{R: 2.0, r: 0.9, v: 1.3, D: 1.1}, {R: 1.5, r: 0.5, v: 0.7, D: 0.6}]
# (4)：t_c(0)=640 s と Δ_m=120° から r, v
Rn = 6.4e3
def eqs(x):
    rv, vv = x
    return [tc({R: Rn, r: rv, v: vv, D: 1e-9}) - 640, cosm({R: Rn, r: rv}) - np.cos(np.radians(60))]
rn, vn = fsolve(eqs, [3000, 9])
dn = tc({R: Rn, r: rn, v: vn, D: np.radians(60)}) - tp({R: Rn, v: vn, D: np.radians(60)})
# (3)：Δ=Δ_m で一致
Dm = 2*np.arccos(rn/Rn)
assert abs(tc({R: Rn, r: rn, v: vn, D: Dm}) - tp({R: Rn, v: vn, D: Dm})) < 1e-6
print(rn, vn, dn)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 't_P', tp), ('1', 'cos(Δ_m/2)', cosm), ('2', 't_c', tc)], vals=vals, tol=1e-6,
      skip={('4', 'r'): '下で照合', ('4', 'v'): '下で照合', ('5', '遅れ'): '下で照合'})
check(__file__, [('4', 'r', rn), ('4', 'v', vn), ('5', '遅れ', dn)], vals={}, tol=3e-2,
      skip={('1', 't_P'): '上で照合', ('1', 'cos(Δ_m/2)'): '上で照合', ('2', 't_c'): '上で照合'})

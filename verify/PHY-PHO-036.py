# PHY-PHO-036：プリズムを通る光の力（2次元の光線追跡：屈折の法則と全反射をベクトルで）
import numpy as np, sympy as sp

def refract(d, nrm, n1, n2):
    """d：進む向き，nrm：入射側を向く単位法線。全反射なら反射の向き"""
    ci = -d @ nrm; r = n1/n2; k = 1 - r*r*(1-ci*ci)
    if k < 0: return d + 2*ci*nrm, 'TIR'
    return r*d + (r*ci - np.sqrt(k))*nrm, 'out'

def trace(poly, p, d, n):
    """凸多角形 poly（反時計回り）に外から入る光線を追い，最後に出ていく向きを返す"""
    inside = False; steps = 0
    while steps < 20:
        steps += 1; best = None
        for i in range(len(poly)):
            a, b = np.array(poly[i], float), np.array(poly[(i+1) % len(poly)], float)
            e = b-a; M = np.array([d, -e]).T
            try: t, s = np.linalg.solve(M, a-p)
            except np.linalg.LinAlgError: continue
            if t > 1e-9 and 0 <= s <= 1 and (best is None or t < best[0]):
                out = np.array([e[1], -e[0]]); out /= np.linalg.norm(out)   # 反時計回りなので外向き法線
                best = (t, out)
        if best is None: return d
        t, out = best; p = p + t*d
        if not inside:
            d, _ = refract(d, out, 1.0, n); inside = True
        else:
            d2, kind = refract(d, -out, n, 1.0)
            if kind == 'out': return d2
            d = d2
    raise RuntimeError

def force(poly, p, d, n, Pc=1.0):
    d = d/np.linalg.norm(d); dout = trace(poly, p, d, n)
    return Pc*(d-dout), dout

tri = [(0, 0), (1, 0), (0, 1)]            # 直角が原点（左下），斜面は (1,0)-(0,1)
Fa, da = force(tri, np.array([-1, 0.3]), np.array([1.0, 0]), 1.5)
assert np.allclose(da, [0, -1]) and abs(np.linalg.norm(Fa)-np.sqrt(2)) < 1e-12 and np.allclose(Fa/np.linalg.norm(Fa), [1/np.sqrt(2)]*2)
Fb, db = force(tri, np.array([1.1, 0.75]), np.array([-1.0, -1]), 1.5)
assert np.allclose(db, np.array([1, 1])/np.sqrt(2)) and abs(np.linalg.norm(Fb)-2) < 1e-12
# 全反射の境目：n を走査
def exits_bottom(n): return np.allclose(force(tri, np.array([-1, 0.3]), np.array([1.0, 0]), n)[1], [0, -1])
assert exits_bottom(np.sqrt(2)+1e-6) and not exits_bottom(np.sqrt(2)-1e-6)
Fp, dp = force(tri, np.array([-1, 0.3]), np.array([1.0, 0]), np.sqrt(2)-1e-14)   # 境目の直下（極限）
Fprime = np.linalg.norm(Fp); print('n=√2-0: 出る向き', dp, ' F\'=', Fprime)
# (3) 正三角形 n=√3，中で底面に平行になる入射
s3 = np.sqrt(3)
eq = [(-0.5, 0), (0.5, 0), (0, s3/2)]
din = np.array([np.cos(np.pi/6), np.sin(np.pi/6)])
Fc, dc = force(eq, np.array([-0.25, s3/4*0.6])-0.8*din, din, s3)
Dc = np.degrees(np.arccos(din @ dc))
inc = 60.0   # 入射角：左の面の法線 (−√3/2, 1/2) と入射の向きのなす角
nl = np.array([-s3/2, 0.5]); inc = np.degrees(np.arccos(-din @ nl))
print('入射角', inc, ' D', Dc, ' F_c', Fc)
assert np.allclose(Fc/np.linalg.norm(Fc), [0, 1])   # 底面に垂直で頂点の向き
# (4) 一般の D：プリズムの中の光線を回して D を変え，成分を数値で
D = sp.Symbol('D', positive=True); P, c = sp.symbols('P c', positive=True)
def comps(s):
    Dv = float(s[D]); dout = np.array([np.cos(Dv), -np.sin(Dv)]); F = float(s[P])/float(s[c])*(np.array([1, 0])-dout)
    return F
from scipy.optimize import minimize_scalar
Dmax = minimize_scalar(lambda x: -np.sin(x), bounds=(0.01, np.pi), method='bounded', options={'xatol': 1e-10}).x

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets = [{P: 1.7, c: 0.6, D: 0.8}, {P: 0.9, c: 2.3, D: 2.4}]
check(__file__, [('1', 'F_a', lambda s: float(s[P])/float(s[c])*np.linalg.norm(Fa)), ('2', 'F_b', lambda s: float(s[P])/float(s[c])*np.linalg.norm(Fb)),
                 ('3', 'F_c', lambda s: float(s[P])/float(s[c])*np.linalg.norm(Fc)),
                 ('4', 'F_∥', lambda s: comps(s)[0]), ('4', 'F_⊥', lambda s: comps(s)[1]),
                 ('5', "F'", lambda s: float(s[P])/float(s[c])*Fprime)], vals=sets, tol=1e-6,
      skip={('3', '入射角'): '下で照合', ('3', 'D'): '下で照合', ('4', 'D'): '下で照合'})
check(__file__, [('3', '入射角', inc), ('3', 'D', Dc), ('4', 'D', Dmax)], vals={}, tol=1e-6,
      skip={(p, k): '上で照合' for p, k in [('1', 'F_a'), ('2', 'F_b'), ('3', 'F_c'), ('4', 'F_∥'), ('4', 'F_⊥'), ('5', "F'")]})

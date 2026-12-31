# 球＋逆符号の球殻：囲む電荷から電場、電場の数値積分で電位、球殻の力は「球からの引力」と「殻の他の部分からの反発」を直接積分して求め直す
import numpy as np
from scipy.integrate import quad
k, Q, a, b, q, m = 1.3, 0.9, 0.7, 1.6, 0.5, 1.1
def Qin(r): return Q*min(r, a)**3/a**3 - (Q if r > b else 0)
E = lambda r: k*Qin(r)/r**2
r1, r2, r3 = 0.4, 1.1, 2.3
VO = quad(E, 1e-12, a)[0] + quad(E, a, b)[0] + quad(E, b, 50, limit=200)[0]
vmin = np.sqrt(2*q*VO/m)
# (4) b=2a、K0=kQq/(2a) の折り返し点
from scipy.optimize import brentq
bb = 2*a
Vr = lambda r: quad(lambda s: k*(Q*min(s, a)**3/a**3)/s**2, r, bb)[0]
rt = brentq(lambda r: q*Vr(r) - k*Q*q/(2*a), a*0.5, bb*0.999)
# (5) 北極の単位面積の電荷にはたらく力（外向きを正）
sig = -Q/(4*np.pi*b**2)
f_sphere = sig*k*Q/b**2
f_self = quad(lambda th: k*sig**2*b*(1-np.cos(th))/(2*b*np.sin(th/2))**3*2*np.pi*b**2*np.sin(th), 1e-9, np.pi)[0]
fnet = f_sphere + f_self
print('VO =', VO, ' rt/a =', rt/a, ' 力（外向き正）=', fnet)
assert fnet < 0
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# (1) の 3 つの欄は r の範囲が違うので、ここで個別に式と比べる（check では r<a の欄だけを r=r1 で比べる）
assert abs(E(r2) - k*Q/r2**2) < 1e-12 and abs(E(r3)) < 1e-12
check(__file__, [('1', 'r<aの電場の強さ', lambda _: E(r1)), ('1', 'r>bの電場の強さ', lambda _: E(r3)),
                 ('2', 'V_O', VO), ('3', 'v_min', vmin), ('4', 1, rt), ('5', '単位面積あたりの力', -fnet)],
      vals={'k': k, 'Q': Q, 'a': a, 'b': b, 'q': q, 'm': m, 'r': r1}, tol=1e-6,
      skip={('1', 'a<r<bの電場の強さ'): 'r の範囲が違うので上の assert で r=r2 として比べた'})

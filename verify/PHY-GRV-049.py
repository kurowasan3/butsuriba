# PHY-GRV-049：円柱の上面の中心の重力．円柱を (r,z) で2重積分して点の万有引力の鉛直成分を直接足す（円板の公式は使わない）
import sys, pathlib, math
from scipy.integrate import dblquad
from scipy.integrate import quad
def gP(G, rho, a, h):
    # P を原点とする球座標（距離 s，鉛直からの角 ψ）で，体積要素 2π s^2 sinψ ds dψ の鉛直成分 G ρ cosψ / s^2 を足す．
    # s で積分すると円柱の境界までの長さ min(a/sinψ, h/cosψ) になる
    f = lambda p: 2*math.pi*G*rho*math.sin(p)*math.cos(p)*min(a/math.sin(p), h/math.cos(p))
    p0 = math.atan2(a, h)
    return quad(f, 0, p0, epsabs=0, epsrel=1e-12)[0] + quad(f, p0, math.pi/2, epsabs=0, epsrel=1e-12)[0]
def gsphere(G, rho, R):    # 球も殻に分けず，(r,θ) の2重積分で直接
    return dblquad(lambda th, r: G*rho*2*math.pi*r*r*math.sin(th)*(R - r*math.cos(th))/(R*R + r*r - 2*R*r*math.cos(th))**1.5,
                   0, R*(1-1e-9), 0, math.pi, epsabs=1e-12, epsrel=1e-10)[0]
ratio = gP(1, 1, (2/3)**(1/3), 2*(2/3)**(1/3))/gsphere(1, 1, 1)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [dict(G=1.3, rho=0.8, R=1.7, a=1.1, h=0.6), dict(G=0.6, rho=2.1, R=0.9, a=0.5, h=1.4)]
check(__file__, [('1', 'g_0', lambda s: gsphere(s['G'], s['rho'], s['R'])), ('2', 'g_P', lambda s: gP(s['G'], s['rho'], s['a'], s['h'])),
                 ('4', 'g_P/g_0', ratio), ('4', '値', round(ratio, 2))], vals=vals, tol=1e-6,
      skip={('3', 'h≪a'): '極限は下の別の照合で比べる', ('3', 'h≫a'): '同上'})
# (3) 極限：h/a を極端にして比を確かめる
lim = [dict(G=1.3, rho=0.8, a=1.0, h=1e-4), dict(G=0.6, rho=2.1, a=1.0, h=2e-4)]
big = [dict(G=1.3, rho=0.8, a=1e-4, h=1.0), dict(G=0.6, rho=2.1, a=2e-4, h=1.0)]
for s in lim: assert abs(gP(**s)/(2*math.pi*s['G']*s['rho']*s['h']) - 1) < 1e-3
for s in big: assert abs(gP(**s)/(2*math.pi*s['G']*s['rho']*s['a']) - 1) < 1e-3
check(__file__, [('3', 'h≪a', lambda s: gP(s['G'], s['rho'], s['a'], s['h']*1e-5)*1e5), ('3', 'h≫a', lambda s: gP(s['G'], s['rho'], s['a']*1e-5, s['h'])*1e5)],
      vals=vals, tol=1e-4, skip={('1', 'g_0'): '上で照合済み', ('2', 'g_P'): '同上', ('4', 'g_P/g_0'): '同上', ('4', '値'): '同上'})

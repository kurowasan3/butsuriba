# PHY-GRV-044：修正ニュートン力学．a は a μ(a/a0)=g_N を数値で解き（mpmath の高精度で），極限・区間は太陽と地球の厳密な引力から数値で出す
import sys, pathlib
import mpmath as mp
mp.mp.dps = 60
mu = lambda x: x/mp.sqrt(1+x**2)
def acc(g, a0): return mp.findroot(lambda a: a*mu(a/a0) - g, max(g, mp.sqrt(g*a0)))
# (2) 深い領域で円運動の速さが半径によらず (GMa0)^(1/4) に近づく
def vcirc(GM, a0, r): return mp.sqrt(acc(GM/r**2, a0)*r)
GM_, a0_ = mp.mpf('1.7'), mp.mpf('0.9')
assert abs(vcirc(GM_, a0_, mp.mpf(10)**6)/(GM_*a0_)**0.25 - 1) < 1e-5
v2 = float(f"{float((mp.mpf('6.7e-11')*mp.mpf('2.0e41')*mp.mpf('1.2e-10'))**0.25):.2g}")
# (3) 地表でのずれ（厳密に解いた a から）
dEarth = float(f"{float(acc(mp.mpf('9.8'), mp.mpf('1.2e-10'))/mp.mpf('9.8') - 1):.2g}")
# (4) 太陽と地球の引力が厳密につり合う点と，|g_N|<a0 の区間の長さ
GME, R = mp.mpf('4.0e14'), mp.mpf('1.5e11'); GMS = GME/mp.mpf('3.0e-6'); a0 = mp.mpf('1.2e-10')
gN = lambda y: GMS/y**2 - GME/(R-y)**2            # 太陽から y の点（太陽向き正）
yS = mp.findroot(gN, R*(1-mp.mpf('1.73e-3')))
x1 = mp.findroot(lambda y: gN(y) - a0, yS); x2 = mp.findroot(lambda y: gN(y) + a0, yS)
w4 = float(f"{float(abs(x1-x2)):.2g}"); tau = float(f"{w4/1.0e3:.2g}")
assert abs(float(R-yS)/float(R*mp.sqrt(mp.mpf('3.0e-6'))) - 1) < 3e-3
def d_exact(s):                                     # 厳密なつり合い点（d≪R の近似と比べるので M_E/M_S を小さくとる）．地球から u R の点
    from scipy.optimize import brentq
    u = brentq(lambda u: s['M_S']/(1-u)**2 - s['M_E']/u**2, 1e-12, 0.5, xtol=1e-300, rtol=1e-15)
    return u*s['R']
def w_exact(s):                                     # 地球の引力の変化だけ（問題の仮定）で，S から両側に g_N=a0 となる点を数値で探す
    from scipy.optimize import brentq
    GE, d, A = s['G']*s['M_E'], s['d'], s['a_0']
    f = lambda x: (GE/d**2 - GE/(d+x)**2)/A
    return brentq(lambda x: f(x) - 1, 0, d, xtol=1e-300, rtol=1e-14) - brentq(lambda x: f(x) + 1, -d/2, 0, xtol=1e-300, rtol=1e-14)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [dict(g_N=0.37, a_0=1.3, G=1.1, M=2.0, M_E=1e-9, M_S=1.0, R=1.0, d=3.0), dict(g_N=5.0, a_0=0.2, G=0.7, M=3.3, M_E=2e-9, M_S=1.5, R=2.0, d=1.7)]
check(__file__, [('1', 'a', lambda s: float(acc(mp.mpf(s['g_N']), mp.mpf(s['a_0'])))),
                 ('2', 'a', lambda s: float(acc(mp.mpf(s['g_N'])*mp.mpf('1e-12'), mp.mpf(s['a_0']))/mp.sqrt(mp.mpf('1e-12')))),
                 ('2', 'v', lambda s: float(vcirc(mp.mpf(s['G'])*s['M'], mp.mpf(s['a_0']), mp.mpf(10)**8))), ('2', 'v の値', v2),
                 ('3', 'δ', lambda s: float((acc(mp.mpf(s['g_N'])*10**8, mp.mpf(s['a_0']))/(mp.mpf(s['g_N'])*10**8) - 1)*10**16)), ('3', '地表の δ', dEarth),
                 ('4', 'd', d_exact), ('4', 'w', lambda s: w_exact(dict(s, a_0=s['a_0']*1e-14))*1e14), ('4', 'w の値', w4), ('5', 'τ', tau)],
      vals=vals, tol=1e-4)

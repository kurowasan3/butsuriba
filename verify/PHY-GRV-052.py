# PHY-GRV-052：質量放出による軌道の変化．運動方程式を数値積分して，近点・遠点（離心率），遠方の速さ，ゆっくり放出後の半径を求める
import sys, pathlib, math
import numpy as np
from scipy.integrate import solve_ivp
def orbit(GMp, r0, v0, tend):
    f = lambda t, y: [y[2], y[3], -GMp*y[0]/np.hypot(y[0], y[1])**3, -GMp*y[1]/np.hypot(y[0], y[1])**3]
    return solve_ivp(f, (0, tend), [r0, 0, 0, v0], rtol=1e-11, atol=1e-13, dense_output=True)
def ecc(s):
    GM, r0, k = s['G']*s['M'], s['r_0'], s['ae']
    o = orbit(GM*(1-k), r0, math.sqrt(GM/r0), 4*2*math.pi*math.sqrt((r0*(1-k)/(1-2*k))**3/(GM*(1-k))))
    r = np.hypot(o.y[0], o.y[1]); return (r.max()-r.min())/(r.max()+r.min())
def vinf(s):
    GM, r0, k = s['G']*s['M'], s['r_0'], s['alpha']
    o = orbit(GM*(1-k), r0, math.sqrt(GM/r0), 1e5*math.sqrt(r0**3/GM))
    return _vinf_extrap(o, GM*(1-k))
def _vinf_extrap(o, GMp):   # 遠方の2点の速さ v(r) から 1/r → 0 へ直線で外挿（エネルギー保存の式は使わない）
    pts = []
    for t in (o.t[-1]*0.5, o.t[-1]):
        x, y, vx, vy = o.sol(t); pts.append((1/math.hypot(x, y), vx*vx + vy*vy))
    (u1, w1), (u2, w2) = pts
    return math.sqrt(w2 - (w2 - w1)/(u2 - u1)*u2)
def slow(s):                # 質量を 300 周期かけて直線的に減らす
    GM, r0, k = s['G']*s['M'], s['r_0'], s['as_']
    T0 = 2*math.pi*math.sqrt(r0**3/GM); tau = 300*T0
    f = lambda t, y: (lambda GMt: [y[2], y[3], -GMt*y[0]/np.hypot(y[0], y[1])**3, -GMt*y[1]/np.hypot(y[0], y[1])**3])(GM*(1 - k*min(t/tau, 1)))
    o = solve_ivp(f, (0, tau + 3*T0/(1-k)**2), [r0, 0, 0, math.sqrt(GM/r0)], rtol=1e-10, atol=1e-12, dense_output=True)
    tt = np.linspace(tau, o.t[-1], 4000); r = np.hypot(*o.sol(tt)[:2]); return (r.max()+r.min())/2
def a_sudden_small(s):      # α が小さいときの突然の放出の長半径（数値の軌道の近点と遠点から）
    GM, r0, k = s['G']*s['M'], s['r_0'], s['alpha']*1e-3
    o = orbit(GM*(1-k), r0, math.sqrt(GM/r0), 3*2*math.pi*math.sqrt(r0**3/GM))
    r = np.hypot(o.y[0], o.y[1]); return r0 + ((r.max()+r.min())/2 - r0)*1e3
sets = [dict(G=1.0, M=1.3, m=0.01, r_0=1.1, alpha=0.7, ae=0.3, as_=0.3), dict(G=0.8, M=2.0, m=0.02, r_0=0.6, alpha=0.55, ae=0.12, as_=0.12)]
for s in sets:
    GM = s['G']*s['M']
    s['_E'] = 0.5*s['m']*GM/s['r_0'] - s['G']*(1-s['alpha'])*s['M']*s['m']/s['r_0']
    s['_e'] = ecc(s); s['_v'] = vinf(s); s['_r1'] = slow(s)
    assert s['_E'] > 0 and ecc(dict(s, ae=0.49)) < 1          # alpha=0.7, 0.55 で脱出，0.49 では束縛
# 照合では (2)(4) の α を ae，as_ として別の値で渡せないので，α を差し替えた組を作る
from copy import deepcopy
setE = [dict(s, alpha=s['ae']) for s in sets]; setS = [dict(s, alpha=s['as_']) for s in sets]
dr5 = float(f"{1.5e11*((1/(1-1e-13))-1):.2g}")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'E', lambda s: s['_E']), ('3', 'v_∞', lambda s: s['_v'])], vals=sets, tol=1e-4,
      skip={('2', 'e'): '下の組で比べる', ('4', 'r_1'): '下の組で比べる', ('4', 'a'): '下の組で比べる', ('4', 'α の1次の r_1'): '下の組で比べる', ('5', 'Δr'): '下で比べる'})
check(__file__, [('2', 'e', lambda s: s['_e'])], vals=setE, tol=1e-6,
      skip={('1', 'E'): '上で比べた', ('3', 'v_∞'): '上で比べた', ('4', 'r_1'): '下', ('4', 'a'): '下', ('4', 'α の1次の r_1'): '下', ('5', 'Δr'): '下'})
check(__file__, [('4', 'r_1', lambda s: s['_r1'])], vals=setS, tol=3e-3,
      skip={('1', 'E'): '上', ('3', 'v_∞'): '上', ('2', 'e'): '上', ('4', 'a'): '下', ('4', 'α の1次の r_1'): '下', ('5', 'Δr'): '下'})
small = [dict(s, alpha=s['ae']) for s in sets]
check(__file__, [('4', 'a', a_sudden_small), ('4', 'α の1次の r_1', lambda s: s['r_0']*(1/(1-s['alpha']*1e-3) - 1)*1e3 + s['r_0']), ('5', 'Δr', dr5)],
      vals=small, tol=2e-3, skip={('1', 'E'): '上', ('3', 'v_∞'): '上', ('2', 'e'): '上', ('4', 'r_1'): '上'})

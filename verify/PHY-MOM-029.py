# PHY-MOM-029 検算：命綱で結ばれた宇宙飛行士と宇宙船
# 床（慣性系）で A，B の運動をそのまま数値で追う：たるんでいる間は等速，張る瞬間は撃力 I（未知数）を
# 「命綱方向の相対速度 0」で決め，その後は拘束力（張力）を毎時刻求めながら積分する．
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m, w, l = sp.symbols('m w l', positive=True)

def simulate(mv, wv, lv, phi=np.pi/4, mB_ratio=3.0):
    mA, mB = mv, mB_ratio*mv
    rA0, rB0 = np.array([lv/np.sqrt(2), 0.0]), np.array([0.0, 0.0])
    rel = wv*np.array([np.cos(phi), np.sin(phi)])
    # 押した直後：運動量 0，相対速度 rel
    uA, uB = rel*mB/(mA+mB), -rel*mA/(mA+mB)
    dist = lambda t: np.linalg.norm((rA0+uA*t) - (rB0+uB*t)) - lv
    t0 = brentq(dist, 0, 100*lv/wv)
    rA, rB = rA0+uA*t0, rB0+uB*t0
    n = (rA-rB)/lv
    I = sp.symbols('I')
    Iv = float(sp.solve(sp.Eq(float((uA-uB)@n) - I/mA - I/mB, 0), I)[0])   # A に -I n，B に +I n
    uA2, uB2 = uA - Iv*n/mA, uB + Iv*n/mB
    K0 = 0.5*mA*uA@uA + 0.5*mB*uB@uB; K1 = 0.5*mA*uA2@uA2 + 0.5*mB*uB2@uB2
    def rhs(t, y):
        a, b, va, vb = y[0:2], y[2:4], y[4:6], y[6:8]
        d = a-b; dd = va-vb
        lam = dd@dd/(d@d*(1/mA+1/mB))
        return np.r_[va, vb, -lam*d/mA, lam*d/mB]
    sol = solve_ivp(rhs, [0, 60*lv/wv], np.r_[rA, rB, uA2, uB2], rtol=1e-11, atol=1e-12, dense_output=True, max_step=lv/wv/50)
    ts = np.linspace(0, 60*lv/wv, 200001); Y = sol.sol(ts)
    ang = np.unwrap(np.arctan2(Y[1]-Y[3], Y[0]-Y[2])); ang -= ang[0]
    tau = np.interp(2*np.pi, np.abs(ang), ts)
    d = Y[0:2]-Y[2:4]; dd = Y[4:6]-Y[6:8]
    S = (np.sum(dd*dd, 0)/np.sum(d*d, 0)/(1/mA+1/mB))*np.sqrt(np.sum(d*d, 0))
    wpar, wperp = abs((uA-uB)@n), abs((uA-uB)[0]*n[1]-(uA-uB)[1]*n[0])
    return dict(vA=np.linalg.norm(uA), vB=np.linalg.norm(uB), t0=t0, wpar=wpar, wperp=wperp, I=Iv, dE=K0-K1, frac=(K0-K1)/K0, S=S.mean(), Sspread=S.std(), tau=tau)
r = simulate(1.3, 0.8, 2.0)
print(r)
assert r['Sspread'] < 1e-6
# 割合が質量比・w によらず，向きだけで決まること，最小値 1/2（垂直に押す）
fr = [simulate(1.0, wv, 2.0, phi, q)['frac'] for wv, q in ((0.5, 3.0), (2.0, 7.0), (1.1, 0.4)) for phi in (np.pi/4,)]
assert max(fr) - min(fr) < 1e-9 and abs(fr[0] - 0.75) < 1e-9
phis = np.linspace(0.05, np.pi-0.05, 41)
frs = [simulate(1.0, 1.0, 2.0, p)['frac'] for p in phis]
print('min frac', min(frs), 'at', phis[int(np.argmin(frs))])
assert abs(min(frs) - 0.5) < 1e-3 and abs(phis[int(np.argmin(frs))] - np.pi/2) < 0.03

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sims = {}
def S(key):
    def f(vals):
        k = (float(vals[m]), float(vals[w]), float(vals[l]))
        if k not in sims: sims[k] = simulate(*k)
        return sims[k][key]
    return f
_v = [{m: 1.3, w: 0.8, l: 2.0}, {m: 0.7, w: 2.3, l: 0.9}]
check(__file__, [('1', 'v_A', S('vA')), ('1', 'v_B', S('vB')), ('2', 't_0', S('t0')), ('2', 'w_∥', S('wpar')), ('2', 'w_⊥', S('wperp')),
                 ('3', 'I', S('I')), ('4', 'ΔE', S('dE')), ('4', '何倍か', S('frac')), ('5', 'S', S('S')), ('5', 'τ', S('tau')),
                 ('6', '割合の最小値', 0.5)], vals=_v, tol=2e-5)

# PHY-OSC-097 : U = k r^n の中心力（直交座標で数値積分して，周期・近点遠点・近点の進む角を測る）
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
m, k, n, r, vc = sp.symbols('m k n r v_c', positive=True)
def orbit(nv, mv, kv, x0, vy0, tmax, npts=400001):
    def f(t, s):
        rr = np.hypot(s[0], s[1]); F = nv*kv*rr**(nv-1)
        return [s[2], s[3], -F*s[0]/rr/mv, -F*s[1]/rr/mv]
    sol = solve_ivp(f, [0, tmax], [x0, 0, 0, vy0], rtol=1e-11, atol=1e-13, dense_output=True)
    ts = np.linspace(0, tmax, npts); return ts, sol.sol(ts)
def circ_period(nv, mv, kv, rv):
    v = np.sqrt(nv*kv*rv**nv/mv)
    ts, X = orbit(nv, mv, kv, rv, v, 4*np.pi*rv/v)
    ph = np.unwrap(np.arctan2(X[1], X[0])); assert np.allclose(np.hypot(X[0], X[1]), rv, rtol=1e-8)
    return 2*np.pi/((ph[-1]-ph[0])/(ts[-1]-ts[0])), v
# (2) 周期比が 1/2 となる n を探す
for nv in range(1, 9):
    if abs(circ_period(nv, 1.0, 1.0, 2.0)[0]/circ_period(nv, 1.0, 1.0, 1.0)[0] - 0.5) < 1e-6:
        nfound = nv
assert nfound == 4
# (3) r0 で v1 = √10 vc を与えると最大 2 r0、そこで v1/2
r0 = 0.7; mv, kv = 1.3, 0.9
vcv = np.sqrt(4*kv*r0**4/mv)
ts, X = orbit(4, mv, kv, r0, np.sqrt(10)*vcv, 5)
R = np.hypot(X[0], X[1]); i = np.argmax(R)
assert abs(R.max() - 2*r0) < 1e-6 and abs(np.hypot(X[2][i], X[3][i]) - np.sqrt(10)*vcv/2) < 1e-5
# (4) n=4 のほぼ円：近点から近点までの角
def apsidal(nv):
    vv = np.sqrt(nv*1.0*1.0**nv/1.0)*1.002
    ts, X = orbit(nv, 1.0, 1.0, 1.0, vv, 60, 600001)
    R = np.hypot(X[0], X[1]); ph = np.unwrap(np.arctan2(X[1], X[0]))
    idx = [j for j in range(1, len(R)-1) if R[j] < R[j-1] and R[j] <= R[j+1]]
    return np.degrees(np.mean(np.diff(ph[idx])))
a4 = apsidal(4); a2 = apsidal(2)
print(a4, a2)
assert abs(a4 - 360/np.sqrt(6)) < 0.3 and abs(a2 - 180) < 0.2 and abs(apsidal(3) - 360/np.sqrt(5)) < 0.3   # ω_r/Ω = √(n+2) を n=2,3,4 で
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 1.3, k: 0.9, n: 3, r: 0.8, vc: 2.0}, {m: 0.5, k: 2.1, n: 5, r: 1.4, vc: 0.7}]
check(__file__, [('1', 'v', lambda s: circ_period(int(s[n]), s[m], s[k], s[r])[1]), ('1', 'T', lambda s: circ_period(int(s[n]), s[m], s[k], s[r])[0]),
                 ('2', 'n', nfound), ('2', 'K/U', sp.Rational(nfound, 2)),
                 ('3', 'v_1', sp.sqrt(10)*vc), ('3', 'v_2', sp.sqrt(10)*vc/2),
                 ('4', 'ω_r/Ω', sp.sqrt(n + 2)), ('4', '角', a4), ('5', 'n', 2), ('5', '回数', round(360/a2))], vals=vals, tol=5e-3)

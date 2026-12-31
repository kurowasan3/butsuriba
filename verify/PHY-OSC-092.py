# PHY-OSC-092 : 等方的なばね振り子を回転するカメラから見る（数値積分＋座標変換で楕円の向きの回転を測る）
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
a, Om, w0 = sp.symbols('a Omega omega_0', positive=True)
def run(av, Omv, w0v, tmax, n=200001):
    # 回転系で静止 → 慣性系の初速度 Ω × r
    f = lambda t, s: [s[2], s[3], -w0v**2*s[0], -w0v**2*s[1]]
    r = solve_ivp(f, [0, tmax], [av, 0, 0, Omv*av], rtol=1e-11, atol=1e-13, dense_output=True)
    ts = np.linspace(0, tmax, n); X = r.sol(ts)
    return ts, X
av, Omv, w0v = 0.3, 0.2, 3.0
ts, X = run(av, Omv, w0v, 2*np.pi/w0v)
V0 = np.hypot(X[2][0], X[3][0]); b_num = np.abs(X[1]).max()
assert abs(V0 - Omv*av) < 1e-12 and abs(b_num - Omv*av/w0v) < 1e-8
# 映像の座標：角 -Ω t だけ回す。長軸の向き＝最も遠い点の向き
def far_dirs(av, Omv, w0v, tmax):
    ts, X = run(av, Omv, w0v, tmax, 400001)
    c, s = np.cos(-Omv*ts), np.sin(-Omv*ts)
    xr = c*X[0] - s*X[1]; yr = s*X[0] + c*X[1]
    rr = np.hypot(xr, yr)
    idx = [i for i in range(1, len(rr)-1) if rr[i] > rr[i-1] and rr[i] >= rr[i+1]]
    ang = np.unwrap(2*np.arctan2(yr[idx], xr[idx]))/2   # 直線の向き（180° の不定性を除く）
    return ts[idx], ang
tf, ang = far_dirs(av, Omv, w0v, 60)
rate = np.polyfit(tf, ang, 1)[0]
print('rate', rate)
assert abs(rate + Omv) < 1e-4   # 時計回り（負）に Ω
T1 = np.pi/abs(rate)
# (3) 20 往復で 30°
w0v = 1.0; Omv = w0v/240
tf, ang = far_dirs(1.0, Omv, w0v, 40*np.pi)
turned = np.degrees(ang[-1] - ang[0]) * (40*np.pi)/(tf[-1] - tf[0])
assert abs(turned + 30) < 0.1, turned
# (4)
lam = np.degrees(np.arcsin((np.pi/2/12.0)/(2*np.pi/23.9)))
print('lambda', lam)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{a: 0.3, Om: 0.2, w0: 3.0}, {a: 1.1, Om: 0.05, w0: 0.7}]
check(__file__, [('1', 'V', Om*a), ('1', 'b', lambda s: run(s[a], s[Om], s[w0], 2*np.pi/s[w0])[1][1].max()),
                 ('2', 'T_1', sp.pi/Om), ('3', 'Ω/ω_0', sp.Rational(1, 240)), ('4', 'λ', lam), ('5', '時間', 23.9)],
      vals=vals, tol=1e-2)

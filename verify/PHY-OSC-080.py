# PHY-OSC-080 : 旋回する飛行機からの投下（ベクトルで機体の運動・箱の放物運動を数値的に追い，着地点を出す）
import numpy as np, sympy as sp, sys, pathlib
v, g, h, al = sp.symbols('v g h alpha', positive=True)
def landing(vv, gv, hv, a):
    R = vv**2/(gv*np.tan(a))
    # 機体は C(0,0) を中心に反時計回り。放す瞬間 θ=0.3
    th = 0.3
    P = R*np.array([np.cos(th), np.sin(th)]); V = vv*np.array([-np.sin(th), np.cos(th)])
    tau = np.sqrt(2*hv/gv)
    # 数値で落下（鉛直は z'' = -g）
    n = 20000; dt = tau/n; z = hv; vz = 0.0; X = P.copy()
    for _ in range(n):
        vz -= gv*dt/2; z += vz*dt; vz -= gv*dt/2; X = X + V*dt
    D = np.linalg.norm(X)
    beta = np.arctan2(X[1], X[0]) - th
    # 機体から見た加速度：箱 (0,0,-g) − 機体 (向心 v^2/R)
    acc = np.array([*(-(vv**2/R)*-P/R), -gv])  # g - a_plane
    # 揚力方向（床の法線）：鉛直から中心側へ α
    lift = np.array([*(-P/R*np.sin(a)), np.cos(a)])
    cosang = acc @ lift/np.linalg.norm(acc)
    return R, 1/np.cos(a), tau, D, np.tan(beta), np.linalg.norm(acc), cosang, z
R_, n_, tau_, D_, tb, am, ca, z = landing(49.0, 9.8, 490.0, np.pi/4)
print(R_, tau_, D_, tb, am, ca)
assert abs(z) < 1e-6 and abs(ca + 1) < 1e-12  # 揚力と逆向き
assert abs(D_ - 245*np.sqrt(5)) < 1e-6 and abs(tb - 2) < 1e-9
# n<=2 で D の最小（α を走査）
als = np.linspace(0.01, np.arccos(0.5), 4001)
Ds = [landing(49.0, 9.8, 490.0, a)[3] for a in als[::200]]
assert np.argmin(Ds) == len(Ds) - 1
Dmin_num = landing(49.0, 9.8, 490.0, np.pi/3)[3]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
fn = lambda idx: (lambda s: landing(s[v], s[g], s[h], s[al])[idx])
vals = [{v: 49.0, g: 9.8, h: 490.0, al: 0.7}, {v: 80.0, g: 9.8, h: 300.0, al: 0.35}]
check(__file__, [('1', 'R', fn(0)), ('1', 'n', fn(1)), ('2', 'τ', fn(2)), ('2', 'D', fn(3)),
                 ('3', 'D', 245*np.sqrt(5)), ('3', 'tanβ', 2), ('4', '加速度の大きさ', fn(5)),
                 ('5', 'D_min', lambda s: landing(s[v], s[g], s[h], np.pi/3)[3])], vals=vals, tol=5e-3)

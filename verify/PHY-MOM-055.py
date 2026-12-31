# 新作（2026-12-31）：なめらかな壁に斜めに当たる剛体ダンベル
# 剛体（慣性モーメント mℓ²/2）の撃力の式を連立で解き，衝突が続く場合はイベント駆動で追う
import numpy as np
def hit(V, om, r, m, l):
    # 位置 r（G から）の球が壁（x=0，法線 +x）に弾性衝突：J を解く
    I = m*l**2/2
    vx = V[0] - om*r[1]
    # 衝突後の vx' = -vx，vx' = vx + J/(2m) + J*r[1]**2/I
    J = -2*vx/(1/(2*m) + r[1]**2/I)
    return V + np.array([J/(2*m), 0]), om - r[1]*J/I, J
def first(m, l, v, a):
    rP = l/2*np.array([-np.cos(a), np.sin(a)])
    V, om, J = hit(np.array([-v, 0.0]), 0.0, rP, m, l)
    rQ = -rP; uQ = V[0] - om*rQ[1]
    KE = 0.5*2*m*V@V + 0.5*(m*l**2/2)*om**2
    assert abs(KE - m*v**2) < 1e-12
    return dict(J=J, VG=np.hypot(*V), om=abs(om), f=0.5*(m*l**2/2)*om**2/(m*v**2), uQ=uQ)
def sequence(m, l, v, a):
    G = np.array([l/2*np.cos(a)+1e-9, 0.0]); V = np.array([-v, 0.0]); th = np.pi-a; om = 0.0   # th：G→P の向き
    for _ in range(10):
        # 次に壁に当たる時刻を細かく探す
        dt = 1e-5*l/v; t = 0; hitk = None
        while t < 5*l/v:
            t += dt
            for k, sg in ((0, 1), (1, -1)):
                x = G[0] + V[0]*t + sg*l/2*np.cos(th+om*t)
                vx = V[0] - sg*l/2*om*np.sin(th+om*t)
                if x < 0 and vx < 0: hitk = k; break
            if hitk is not None: break
        if hitk is None: break
        G = G + V*t; th = th + om*t
        r = (1 if hitk == 0 else -1)*l/2*np.array([np.cos(th), np.sin(th)])
        V, om, _ = hit(V, om, r, m, l)
    return np.hypot(*V), om
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cases = [(0.7, 1.2, 2.0, 0.6), (1.5, 0.4, 0.9, 1.1)]
R = {c[3]: first(*c) for c in cases}
g = lambda k: (lambda V: R[min(R, key=lambda q: abs(q-V['α']))][k])
# f = 1/2 となる α
from scipy.optimize import brentq
ah = brentq(lambda a: first(1, 1, 1, a)['f']-0.5, 0.05, 1.0)
# u_Q < 0 の境目
ac = brentq(lambda a: first(1, 1, 1, a)['uQ'], 0.05, 1.5)
assert abs(np.tan(ac) - 1/np.sqrt(2)) < 1e-9 and first(1, 1, 1, ac+0.01)['uQ'] < 0
VG5, om5 = sequence(1.0, 1.0, 1.0, np.radians(89.95))
assert abs(VG5-1) < 2e-3 and abs(om5) < 5e-3
check(__file__, [('1', 'J', g('J')), ('2', 'V_G', g('VG')), ('2', 'ω', g('om')), ('3', 'f', g('f')), ('3', 'sinα', np.sin(ah)),
  ('4', 'u_Q', g('uQ')), ('5', 'Gの速さ', lambda V: V['v']*VG5), ('5', '角速度', 0)],
  vals=[{'m': c[0], 'l': c[1], 'v': c[2], 'α': c[3]} for c in cases], tol=1e-6)

# PHY-SND-032 風の中の衝撃波：動く媒質の音線の方程式（ω=c|k|+w(z)k_x，定常なパターンは ω=v k_x）を数値積分して，
# 面の傾き・地面に届く点・最も低い高さを直接求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.integrate import solve_ivp
from anscheck import check

def trace(c, v, wfun, dwfun, H, tmax=400.0):
    kx = 1.0
    w0 = wfun(H)
    kz = -np.sqrt(((v - w0) * kx / c) ** 2 - kx ** 2)   # c|k| = (v-w)k_x，下向き
    def rhs(t, y):
        x, z, kz = y
        k = np.hypot(kx, kz)
        return [c * kx / k + wfun(z), c * kz / k, -dwfun(z) * kx]
    ground = lambda t, y: y[1]; ground.terminal = True
    turn = lambda t, y: y[2]; turn.terminal = True
    s = solve_ivp(rhs, [0, tmax], [0.0, H, kz], events=[ground, turn], rtol=1e-10, atol=1e-10, max_step=0.5)
    return s

# (1) 風なし：面の進行方向と，地面に届く点の飛行機の真下からの距離
def no_wind(c, v, H):
    s = trace(c, v, lambda z: 0.0, lambda z: 0.0, H)
    tg = s.t_events[0][0]
    xg = s.y_events[0][0][0]
    # 面の進行方向の cos：k の向き
    kz = s.y[2][0]; cphi = 1 / np.hypot(1, kz)
    # 音線が地面に着いた時刻に，飛行機は v*tg（出発点は音線の出た点＝飛行機の位置）
    return cphi, v * tg - xg

def uni(c, v, w, H=1000.0):
    s = trace(c, v, lambda z: w, lambda z: 0.0, H)
    return 1 / np.hypot(1, s.y[2][0])

sets = [dict(c=320.0, v=500.0, H=9000.0, w=-30.0), dict(c=340.0, v=430.0, H=5000.0, w=25.0)]
check(__file__, [('1', 'cosφ', lambda s: no_wind(s['c'], s['v'], s['H'])[0]),
                 ('1', '距離', lambda s: no_wind(s['c'], s['v'], s['H'])[1]),
                 ('2', 'cosφ', lambda s: uni(s['c'], s['v'], s['w']))], vals=sets, tol=1e-6,
      skip={('4', 'マッハ数'): '下で照合', ('4', '高さ'): '下で照合', ('5', 'v_min'): '下で照合', ('5', 'マッハ数'): '下で照合'})

c, H, U = 320.0, 12000.0, 80.0
wf = lambda z: -U * z / H; dwf = lambda z: -U / H
s = trace(c, 300.0, wf, dwf, H, tmax=1e4)
assert len(s.t_events[0]) == 0 and len(s.t_events[1]) == 1   # 地面に届かず，途中で向きを変える
zmin = s.y_events[1][0][1]
# (5) 地面に届く最小の v を二分法で
lo, hi = 300.0, 400.0
for _ in range(60):
    mid = (lo + hi) / 2
    r = trace(c, mid, wf, dwf, H, tmax=1e4)
    if len(r.t_events[0]): hi = mid
    else: lo = mid
print('最も低い高さ', zmin, '最小の v', hi)
check(__file__, [('4', 'マッハ数', (300.0 + U) / c), ('4', '高さ', zmin), ('5', 'v_min', hi), ('5', 'マッハ数', (hi + U) / c)], vals={}, tol=2e-3,
      skip={('1', 'cosφ'): '上で照合', ('1', '距離'): '上で照合', ('2', 'cosφ'): '上で照合'})

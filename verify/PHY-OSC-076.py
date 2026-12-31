# 新作（2026-12-31）：ばねでつないだ2物体の前の物体が静止物体にくっつく（衝突後を数値積分）
import numpy as np
from scipy.integrate import solve_ivp
def run(m, M, k, v0):
    vAC = m*v0/(m+M)                                    # 瞬間的な衝突（ばねの力は 0）
    lost = 0.5*m*v0**2 - 0.5*(m+M)*vAC**2
    # 変数：xB, xAC, vB, vAC（縮み X = xB - xAC，はじめ 0）
    f = lambda t, y: [y[2], y[3], -k*(y[0]-y[1])/m, k*(y[0]-y[1])/(m+M)]
    w = np.sqrt(k*(1/m + 1/(m+M))); Tp = 2*np.pi/w
    ts = np.linspace(0, 2*Tp, 40001)
    s = solve_ivp(f, [0, 2*Tp], [0, 0, v0, vAC], t_eval=ts, rtol=1e-11, atol=1e-13)
    X = s.y[0]-s.y[1]; i = int(np.argmax(X[:20001]))
    VG = (m*s.y[2, -1] + (m+M)*s.y[3, -1])/(2*m+M)
    Evib = m*v0**2 - lost - 0.5*(2*m+M)*VG**2
    return dict(vAC=vAC, lost=lost, VG=VG, Xmax=X.max(), tmax=ts[i], vBmin=s.y[2].min(), Evib=Evib, ratio=Evib/(m*v0**2), T=Tp)
cs = [{'m': 0.5, 'M': 1.7, 'k': 30.0, 'v_0': 1.2}, {'m': 1.3, 'M': 0.4, 'k': 8.0, 'v_0': 0.6}]
R = [run(c['m'], c['M'], c['k'], c['v_0']) for c in cs]
g = lambda key: (lambda V: R[min(range(2), key=lambda i: abs(cs[i]['m']-V['m']))][key])
assert run(1, 2.2, 1, 1)['vBmin'] < 0 and run(1, 1.8, 1, 1)['vBmin'] > 0
big = run(1.0, 1e7, 4.0, 1.0)
assert abs(big['vBmin']+1) < 1e-5 and abs(big['ratio']-0.5) < 1e-5 and abs(big['T']-2*np.pi*np.sqrt(1/4.0)) < 1e-5
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'V_AC', g('vAC')), ('1', '失われた運動エネルギー', g('lost')), ('2', 'V_G', g('VG')), ('2', 'X_max', g('Xmax')), ('2', '時間', g('tmax')),
  ('3', 'Bの速度の最小値', g('vBmin')), ('4', 'E_vib', g('Evib')), ('4', '倍率', g('ratio')),
  ('5', 'Bの速度の最小値の極限', lambda V: -V['v_0']), ('5', '倍率の極限', 0.5), ('5', '周期の極限', lambda V: 2*np.pi*np.sqrt(V['m']/V['k']))],
  vals=cs, tol=1e-4)

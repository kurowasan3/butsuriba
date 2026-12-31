# 輪のない車輪：ハブの運動を P のまわりの回転の運動方程式で数値積分し，衝突は新しい接点のまわりの角運動量（外積）で処理する
import numpy as np
from scipy.integrate import solve_ivp
def pivot(V, n, l, g, phi_end):
    """φ=-π/n で角速度 V/l から始めて φ_end に達したときの角速度（届かなければ None）"""
    f = lambda t, y: [y[1], g/l*np.sin(y[0])]
    ev = lambda t, y: y[0] - phi_end; ev.terminal = True
    back = lambda t, y: y[1]; back.terminal = True
    s = solve_ivp(f, [0, 1e3], [-np.pi/n, V/l], events=[ev, back], rtol=1e-11, atol=1e-13)
    return s.y_events[0][0][1]*l if len(s.t_events[0]) else None
def collide(U, n, l):
    P_old = np.array([0.0, 0.0]); th = np.pi/n
    H = np.array([l*np.sin(th), l*np.cos(th)])                 # φ=+π/n のハブ
    v = U*np.array([np.cos(th), -np.sin(th)])                    # 古いスポークに垂直（前向き）
    P_new = np.array([2*l*np.sin(th), 0.0])
    r = H - P_new; Lz = r[0]*v[1] - r[1]*v[0]
    return abs(Lz)/l                                             # 衝突後は |r|=l で r に垂直
sets = [{'V': 1.3, 'g': 9.8, 'l': 0.5, 'n': 7, 'φ': 0.2, 'U': 2.0}, {'V': 0.9, 'g': 9.8, 'l': 0.3, 'n': 10, 'φ': -0.1, 'U': 1.1}]
# (1) u(φ)
u1 = lambda s: pivot(s['V'], s['n'], s['l'], s['g'], s['φ'])
# (4)
g, l, n = 9.8, 1.0, 8; V = np.sqrt(0.8*g*l); count = 0
while True:
    U = pivot(V, n, l, g, np.pi/n)
    if U is None: break
    count += 1; V = collide(U, n, l)
print('passes', count)
# (2) 浮かない条件の確認：境界 V^2 = g l cos(π/n) で φ=±π/n の F=0
s = sets[0]; Vb = np.sqrt(s['g']*s['l']*np.cos(np.pi/s['n']))
print('F at boundary', s['g']*np.cos(np.pi/s['n']) - Vb**2/s['l'])
# (5) 大きな n で正確な比を計算
def per_len(n, l): return (1 - (collide(1.0, n, l))**2)/(2*l*np.sin(np.pi/n))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'u', u1),
  ('3', 'V', lambda s: collide(s['U'], s['n'], s['l'])),
  ('3', '倍', lambda s: 1 - (collide(s['U'], s['n'], s['l'])/s['U'])**2),
  ('4', '回数', count),
], vals=sets, tol=1e-6, skip={('5', '倍'): '下で大きな n の値の組で照合'})
big = [{'n': 4000, 'l': 0.7}, {'n': 9000, 'l': 1.6}]
check(__file__, [('5', '倍', lambda s: per_len(s['n'], s['l']))], vals=big, tol=1e-5,
      skip={('1', 'u'): '上で照合', ('3', 'V'): '上で照合', ('3', '倍'): '上で照合', ('4', '回数'): '上で照合'})

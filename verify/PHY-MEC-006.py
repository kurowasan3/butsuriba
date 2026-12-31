# 円筒内の渦糸：鏡像の規則を壁の上の多数の点で（法線成分 0）確かめ，2 次元のベクトルで速度を足し合わせ，
# 1 本の渦糸の運動を数値積分して周期を測る
import numpy as np
from scipy.integrate import solve_ivp
def vel(p, vortices):
    v = np.zeros(2)
    for (s, G) in vortices:
        d = p - s; r2 = d @ d
        v += G/(2*np.pi*r2)*np.array([-d[1], d[0]])
    return v
def with_images(vs, R):
    return vs + [(s*R*R/(s @ s), -G) for s, G in vs]
def check_wall(vs, R):
    for th in np.linspace(0, 2*np.pi, 37):
        p = R*np.array([np.cos(th), np.sin(th)])
        v = vel(p, with_images(vs, R)); assert abs(v @ p)/R < 1e-9*np.linalg.norm(v) + 1e-12
def speeds(s, integrate=True):
    G, R, a = s['Γ'], s['R'], s['a']
    A = np.array([a, 0.0]); vs = [(A, G)]
    check_wall(vs, R)
    allv = with_images(vs, R)
    vB = np.linalg.norm(vel(np.array([R, 0.0]), allv)); vC = np.linalg.norm(vel(np.array([-R, 0.0]), allv))
    v = np.linalg.norm(vel(A, [(sp, Gp) for sp, Gp in allv[1:]]))
    T = None
    if integrate:
      # 運動の数値積分（1 周の時間）
      def f(t, y):
          p = y; return vel(p, [(p*R*R/(p @ p), -G)])
      ev = lambda t, y: y[1]; ev.direction = -1; ev.terminal = True   # 半周（φ=π）を通る時刻
      sol = solve_ivp(f, [0, 1e4], A, events=ev, rtol=1e-11, atol=1e-13)
      T = 2*sol.t_events[0][0]
    # 2 本
    vs2 = [(A, G), (-A, G)]; check_wall(vs2, R)
    all2 = with_images(vs2, R)
    v2 = np.linalg.norm(vel(A, [x for i, x in enumerate(all2) if i != 0]))
    return dict(vB=vB, vC=vC, v=v, T=T, v2=v2)
sets = [{'Γ': 0.7, 'R': 1.0, 'a': 0.4}, {'Γ': 2.3, 'R': 0.5, 'a': 0.37}]
for s in sets: print(speeds(s))
near = [{'Γ': 0.7, 'R': 1.0, 'h': 1e-6}, {'Γ': 2.3, 'R': 3.0, 'h': 3e-6}]
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
S = lambda k: (lambda s: speeds(s)[k])
check(__file__, [('1', 'v_B', S('vB')), ('1', 'v_C', S('vC')), ('2', 'v', S('v')), ('2', 'T', S('T')), ('4', 'v_2', S('v2'))],
      vals=sets, tol=1e-6, skip={('3', 'v'): '下で h の小さい値の組で照合'})
check(__file__, [('3', 'v', lambda s: speeds({'Γ': s['Γ'], 'R': s['R'], 'a': s['R'] - s['h']}, False)['v'])], vals=near, tol=1e-5,
      skip={('1', 'v_B'): '上で照合', ('1', 'v_C'): '上で照合', ('2', 'v'): '上で照合', ('2', 'T'): '上で照合', ('4', 'v_2'): '上で照合'})

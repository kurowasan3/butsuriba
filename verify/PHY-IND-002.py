# 三角形コイル KLM が頂点 K から磁場に入る：磁束を幾何で数値積分し、RC 回路の式を数値で解き直す
import numpy as np
from scipy.integrate import solve_ivp, quad

def flux(s, t):
    B, a, b, v = s['B'], s['a'], s['b'], s['v']
    pen = min(v*t, a)                                     # K から入った長さ
    w = lambda u: b*u/a                                    # K から距離 u の所の幅
    return B*quad(w, 0, pen)[0]

def run(s):
    B, a, b, v, R, C = s['B'], s['a'], s['b'], s['v'], s['R'], s['C']
    T = a/v; h = 1e-6*T
    emf = lambda t: 0.0 if not 0 < t < T else ((flux(s, t+h)-flux(s, t-h))/(2*h) if h < t < T-h else (3*flux(s, t)-4*flux(s, t-h)+flux(s, t-2*h))/(2*h) if t >= T-h else flux(s, t+h)/h - flux(s,0)/h)
    sol = solve_ivp(lambda t, y: [(emf(t) - y[0]/C)/R, emf(t)*(emf(t)-y[0]/C)/R], [0, T], [0, 0], rtol=1e-11, atol=1e-15, max_step=T/2000, dense_output=True)
    return sol, emf

def parts(s, tq):
    B, a, b, v, R, C = s['B'], s['a'], s['b'], s['v'], s['R'], s['C']
    sol, emf = run(s)
    q = sol.sol(tq)[0]; I = (emf(tq) - q/C)/R
    return dict(Phi=flux(s, tq), emf=emf(tq), q=q, I=I)

def late(s):
    """RC ≪ a/v のときの (3)(4)：e^{-a/(vRC)} を 0 とみなせる値の組で計算"""
    B, a, b, v, R, C = s['B'], s['a'], s['b'], s['v'], s['R'], s['C']
    T = a/v; sol, emf = run(s)
    q, Win = sol.sol(T*(1-1e-9))
    I_before = (emf(T*(1-1e-9)) - q/C)/R
    F_before = B*abs(I_before)*b                           # 端点を結ぶ線分（幅 b）に働く力
    I_after = q/C/R                                        # 起電力 0、コンデンサーの電圧だけ
    return dict(F=F_before, Iafter=I_after, W=Win)         # 外力の仕事＝入る間に回路に入ったエネルギー（後は力 0）

sets = [{'B': 1.3, 'a': 2.0, 'b': 0.7, 'v': 1.1, 'R': 0.8, 'C': 0.9, 't': 0.6}, {'B': 0.6, 'a': 1.4, 'b': 1.9, 'v': 0.5, 'R': 2.3, 'C': 0.4, 't': 1.7}]
# (3)(4) 用：RC を十分小さくした組（e^{-a/(vRC)} < 1e-30）
small = [dict(s, R=s['R']*0.01*(s['a']/s['v'])/(s['R']*s['C']*1.0)) for s in sets]
for s in small: assert np.exp(-s['a']/(s['v']*s['R']*s['C'])) < 1e-30
# (5)：RC→0 の極限。RC を小さくしていくと W が ½C(Bbv)^2 に近づくことを外挿で確かめる
for s in sets:
    target = 0.5*s['C']*(s['B']*s['b']*s['v'])**2
    errs = []
    for f in (0.02, 0.01):
        s2 = dict(s, R=f*(s['a']/s['v'])/s['C']); errs.append(late(s2)['W']/target - 1)
    assert abs(errs[1]) < 2e-3 and abs(errs[1]) < abs(errs[0])  # 誤差は (RC/(a/v))^2 程度で減る
    print('W/(½C(Bbv)^2)-1 =', errs)
c1 = {}
P = lambda k: (lambda s: c1.setdefault(tuple(sorted(s.items())), parts(s, s['t']))[k])
c2 = {}
Lt = lambda k: (lambda s: c2.setdefault(tuple(sorted(s.items())), late(s))[k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Φ', P('Phi')), ('1', '起電力の大きさ', P('emf')), ('2', 'q', P('q')), ('2', 'I', P('I'))], vals=sets, tol=1e-6,
      skip={('3', '外力の大きさ'): '下の RC の小さい組で照合', ('4', '電流の大きさ'): '同左', ('4', '外力の大きさ'): '0（一様磁場中の閉回路）。下で照合',
            ('5', 'W'): 'RC→0 の極限。上の外挿で ½C(Bbv)^2 を確認し、下で照合'})
small = [dict(s, t=0.5*s['a']/s['v']) for s in small]
check(__file__, [('3', '外力の大きさ', Lt('F')), ('4', '電流の大きさ', Lt('Iafter')), ('4', '外力の大きさ', lambda s: 0.0)], vals=small, tol=1e-5,
      skip={('1', 'Φ'): '上で照合', ('1', '起電力の大きさ'): '上で照合', ('2', 'q'): '上で照合', ('2', 'I'): '上で照合',
            ('5', 'W'): 'RC→0 の極限（上の外挿）'})
check(__file__, [('5', 'W', lambda s: 0.5*s['C']*(s['B']*s['b']*s['v'])**2)], vals=sets,
      skip={('1', 'Φ'): '上', ('1', '起電力の大きさ'): '上', ('2', 'q'): '上', ('2', 'I'): '上', ('3', '外力の大きさ'): '上', ('4', '電流の大きさ'): '上', ('4', '外力の大きさ'): '上'})

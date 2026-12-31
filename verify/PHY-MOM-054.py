# 新作（2026-12-31）：回転する正三角形の糸2本を焼き切る（残った糸の張力・エネルギーの分配）
# 切った後の B，C を「非常に硬いばね」でつないで数値積分し，張力の時間平均・速度を確かめる
import numpy as np
from scipy.integrate import solve_ivp
def run(m, l, w):
    R = l/np.sqrt(3)
    ang = {'A': np.pi/2, 'B': np.pi/2+2*np.pi/3, 'C': np.pi/2+4*np.pi/3}
    pos = {k: R*np.array([np.cos(a), np.sin(a)]) for k, a in ang.items()}
    vel = {k: w*np.array([-p[1], p[0]]) for k, p in pos.items()}
    # 切る前：A の加速度は向心加速度 → 2本の張力の合力から T を逆算
    accA = -w**2*pos['A']
    uAB = (pos['B']-pos['A'])/l; uAC = (pos['C']-pos['A'])/l
    T = np.linalg.norm(m*accA)/np.dot(uAB+uAC, -pos['A']/R)      # 張力が等しいとして
    Ks = 1e5*m*w**2                                              # 硬いばね
    def f(t, y):
        b, c, vb, vc = y[:2], y[2:4], y[4:6], y[6:]
        d = c-b; L = np.linalg.norm(d); F = Ks*max(L-l, 0)*d/L
        return np.concatenate([vb, vc, F/m, -F/m])
    tend = 2*np.pi/w
    s = solve_ivp(f, [0, tend], np.concatenate([pos['B'], pos['C'], vel['B'], vel['C']]), rtol=1e-10, atol=1e-13, max_step=5e-3/w, dense_output=True)
    ts = np.linspace(0, tend, 20001)
    Ts = [Ks*max(np.linalg.norm(s.sol(t)[2:4]-s.sol(t)[:2])-l, 0) for t in ts]
    Tp = np.mean(Ts)
    vN = (vel['B']+vel['C'])/2
    yend = s.sol(tend); rel = yend[6:]-yend[4:6]; dvec = yend[2:4]-yend[:2]
    omg = abs(dvec[0]*rel[1]-dvec[1]*rel[0])/np.dot(dvec, dvec)
    K = 3*0.5*m*(w*R)**2
    KA = 0.5*m*np.dot(vel['A'], vel['A']); KG = 0.5*2*m*np.dot(vN, vN)
    Krot = 0.5*m*(np.dot(yend[4:6], yend[4:6])+np.dot(yend[6:], yend[6:])) - KG
    return dict(v=w*R, T=T, vA=np.linalg.norm(vel['A']), vN=np.linalg.norm(vN), om=omg, Tp=Tp, KA=KA/K, KG=KG/K, Kr=Krot/K)
cases = [(0.3, 0.9, 2.0), (1.7, 0.4, 5.5)]
R = {c[0]: run(*c) for c in cases}
for r in R.values(): assert abs(r['KA']+r['KG']+r['Kr']-1) < 1e-4
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
g = lambda key: (lambda V: R[min(R, key=lambda q: abs(q-V['m']))][key])
check(__file__, [('1', 'v', g('v')), ('1', 'T', g('T')), ('2', 'Aの速さ', g('vA')), ('2', '中点の速さ', g('vN')), ('2', '角速度', g('om')),
  ('3', '切った後の張力', g('Tp')), ('3', '張力の比', lambda V: g('Tp')(V)/g('T')(V)),
  ('4', 'Aの運動エネルギー', g('KA')), ('4', '重心の運動エネルギー', g('KG')), ('4', '回転の運動エネルギー', g('Kr'))],
  vals=[{'m': c[0], 'l': c[1], 'ω': c[2]} for c in cases], tol=2e-3)

# PHY-GRV-054：標的に届く最小の速さ．打ち出しの向き θ と速さ v から軌道（ラプラス・ルンゲ・レンツベクトル）を作り，
# Q の方向で r=R となる v を θ ごとに解いて，v を θ について最小化する（焦点の幾何は使わない）
import sys, pathlib, math
import numpy as np, warnings
warnings.simplefilter('ignore')
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_ivp
def r_at(GM, R, phi, th, v):
    P = R*np.array([-math.sin(phi), math.cos(phi)]); up = P/R; side = np.array([math.cos(phi), math.sin(phi)])
    V = v*(math.cos(th)*up + math.sin(th)*side)
    h = P[0]*V[1] - P[1]*V[0]
    e = np.array([V[1]*h, -V[0]*h])/GM - up            # e = (v×h)/GM − r̂
    q = np.array([math.sin(phi), math.cos(phi)])         # Q の向き
    return h*h/GM/(1 + e @ q)
def v_need(GM, R, phi, th):
    f = lambda v: r_at(GM, R, phi, th, v) - R
    vs = np.linspace(1e-3, math.sqrt(2*GM/R)*0.999, 400); fs = [f(x) for x in vs]
    for i in range(len(vs)-1):
        if fs[i] < 0 <= fs[i+1] or fs[i] > 0 >= fs[i+1]:
            return brentq(f, vs[i], vs[i+1], xtol=1e-14)
    return math.inf
def best(GM, R, phi):
    res = minimize_scalar(lambda th: v_need(GM, R, phi, th), bounds=(0.05, math.pi/2 - 1e-9 if phi < math.pi/2 - 1e-6 else math.pi/2), method='bounded', options={'xatol': 1e-10})
    return res.fun, res.x
def a_of(GM, R, v): return 1/(2/R - v*v/GM)               # エネルギーから長半径
sets = [dict(G=1.0, M=1.3, R=0.9, phi=0.6), dict(G=0.7, M=2.0, R=1.4, phi=1.1)]
for s in sets:
    s['_v'], s['_th'] = best(s['G']*s['M'], s['R'], s['phi']); s['_a'] = a_of(s['G']*s['M'], s['R'], s['_v'])
# (4) 小さい φ：v_min^2/(gL) と θ
GM, R, ph = 1.0, 1.0, 1e-3
v4, th4 = best(GM, R, ph); L = 2*R*math.sin(ph); g = GM/R**2
small = [dict(g=0.8, L=1.7), dict(g=2.1, L=0.4)]
# (5) φ=π/2：最小の速さで打ち出した物体の到着時間を数値積分で
vv, tt = best(1.0, 1.0, math.pi/2 - 1e-7)
ev = lambda t, y: y[0]; ev.terminal = True; ev.direction = 1
sol = solve_ivp(lambda t, y: [y[2], y[3], -y[0]/np.hypot(y[0], y[1])**3, -y[1]/np.hypot(y[0], y[1])**3], (0, 10),
                [-1.0, 0.0, -vv*math.cos(tt), vv*math.sin(tt)], events=ev, rtol=1e-11, atol=1e-13)
t5 = 2*sol.t_events[0][0]                                  # P=(-1,0) から x=0 の頂点までが Q=(1,0) までの半分（対称）
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'a_min', lambda s: s['_a']), ('2', 'v_min', lambda s: s['_v']), ('3', 'θ', lambda s: s['_th'])], vals=sets, tol=2e-6,
      skip={('4', 'v_min'): '下で比べる', ('4', 'θ'): '下で比べる', ('5', 't'): '下で比べる'})
check(__file__, [('4', 'v_min', lambda s: v4/math.sqrt(g*L)*math.sqrt(s['g']*s['L'])), ('4', 'θ', th4),
                 ('5', 't', lambda s: t5*math.sqrt(s['L']**3/s['g']))], vals=[dict(s, G=s['g'], M=1.0, R=s['L']) for s in small], tol=1e-3,
      skip={('1', 'a_min'): '上で比べた', ('2', 'v_min'): '上で比べた', ('3', 'θ'): '上で比べた'})

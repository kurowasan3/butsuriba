# PHY-OSC-007 検算：鉛直ばね上の板にのせた物体が離れる運動
# A と B の間を「押すだけの硬いばね（ペナルティ接触）」でつなぎ，2物体の運動方程式を数値積分する．
# 離れる位置・時刻・速さは垂直抗力の式を使わずに，接触力が 0 になる瞬間として求まる．
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
M, m, g, k, D = sp.symbols('M m g k D', positive=True)
KC = 1e8
def simulate(Mv, mv, gv, kv, Dv, tend=None):
    # B の底面の位置 yb（接触時に A と同じ），めり込み s = yA - yb．接触力は減衰つきで，押す向きだけ
    mu_ = Mv*mv/(Mv+mv); C = 2*np.sqrt(KC*mu_)
    a0 = (kv*Dv - (Mv+mv)*gv)/(Mv+mv)
    s0 = mv*(gv + a0)/KC                       # 放した瞬間の接触力 m(g+a0) に合わせたはじめのめり込み
    y0 = [-Dv, 0.0, -Dv - s0, 0.0]
    def Fc(y):
        return max(KC*(y[0] - y[2]) + C*(y[1] - y[3]), 0.0) if y[0] > y[2] else 0.0
    def rhs(t, y):
        F = Fc(y)
        return [y[1], (-kv*y[0] - Mv*gv - F)/Mv, y[3], (F - mv*gv)/mv]
    sep = lambda t, y: KC*(y[0] - y[2]) + C*(y[1] - y[3]); sep.terminal = True; sep.direction = -1
    so = solve_ivp(rhs, [0, 20], y0, events=sep, rtol=1e-11, atol=1e-13, max_step=2e-4)
    if not len(so.t_events[0]):
        return None
    ts, ys = so.t_events[0][0], so.y_events[0][0]
    if ys[1] <= 0:                              # 上昇中に離れなかった（最高点を過ぎた）
        return None
    return dict(t1=ts, y1=ys[0], v1=ys[1], state=ys)
vals = dict(M=1.4, m=0.6, g=9.8, k=50.0)
Dv = 3*(1.4+0.6)*9.8/50
r = simulate(1.4, 0.6, 9.8, 50.0, Dv)
print(r['t1'], r['y1'], r['v1'])
# 離れる条件の境界：2(M+m)g/k の前後
Db = 2*(1.4+0.6)*9.8/50
assert simulate(1.4, 0.6, 9.8, 50.0, Db*1.01) is not None and simulate(1.4, 0.6, 9.8, 50.0, Db*0.99, ) is None
# 振動の中心と周期（一体のとき，離れない振幅で）
def joint(Mv, mv, gv, kv, Dv):
    so = solve_ivp(lambda t, y: [y[1], (-kv*y[0] - (Mv+mv)*gv)/(Mv+mv)], [0, 10], [-Dv, 0], rtol=1e-12, atol=1e-14, dense_output=True)
    ts = np.linspace(0, 10, 400001); yy = so.sol(ts)[0]
    mn = ts[1:-1][(yy[1:-1] < yy[:-2]) & (yy[1:-1] <= yy[2:])]
    return (yy.max() + yy.min())/2, mn[0] if mn[0] > 1e-3 else mn[1]
yc0, Tj = joint(1.4, 0.6, 9.8, 50.0, Db*0.9)
# 離れた後：A の単振動（中心と振幅），B の最高点，A の加速度
def after(Mv, mv, gv, kv, Dv):
    r = simulate(Mv, mv, gv, kv, Dv)
    v1 = r['v1']; yA = r['y1']
    so = solve_ivp(lambda t, y: [y[1], (-kv*y[0] - Mv*gv)/Mv], [0, 2*np.pi*np.sqrt(Mv/kv)], [yA, v1], rtol=1e-12, atol=1e-14, max_step=1e-3)
    yc = (so.y[0].max() + so.y[0].min())/2; R = (so.y[0].max() - so.y[0].min())/2
    yB = yA + v1**2/(2*gv)
    aA_after = (-kv*yA - Mv*gv)/Mv
    aA_before = (-kv*yA - (Mv+mv)*gv)/(Mv+mv)
    return dict(r, yc=yc, R=R, yB=yB, aa=aA_after, ab=aA_before)

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cache = {}
def S(key):
    def f(d):
        kk = tuple(float(d[s]) for s in (M, m, g, k))
        if kk not in cache: cache[kk] = after(*kk, 3*(kk[0]+kk[1])*kk[2]/kk[3])
        return cache[kk][key]
    return f
_v = [{M: 1.4, m: 0.6, g: 9.8, k: 50.0}, {M: 0.5, m: 1.7, g: 9.8, k: 120.0}]
check(__file__, [('1', 'y_0', lambda d: joint(*[float(d[s]) for s in (M, m, g, k)], 1.9*float((d[M]+d[m])*d[g]/d[k]))[0]),
                 ('1', 'T', lambda d: joint(*[float(d[s]) for s in (M, m, g, k)], 1.9*float((d[M]+d[m])*d[g]/d[k]))[1]),
                 ('2', 'y_1', S('y1')), ('3', 'v_1', S('v1')), ('3', 't_1', S('t1')), ('3', 'y_B', S('yB')),
                 ('4', 'y_c', S('yc')), ('4', 'R', S('R')), ('5', '直前', S('ab')), ('5', '直後', S('aa'))], vals=_v, tol=2e-4)

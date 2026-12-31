# PHY-MOM-041 検算：物体をのせた台車が壁との衝突をくり返す
# 運動方程式を事象つきで数値積分（すべり中・一体運動・壁で C の速度反転）し，衝突の時刻・力積・すべり距離を数える．
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m, M, mu, g, v0, n = sp.symbols('m M mu g v0 n', positive=True)

def simulate(mv, Mv, muv, gv, v0v, ncol=90):
    # 状態：xC（C の前面の位置，壁は 0，左が負），vC，xB（B の位置，基準は任意），vB
    xC, vC, xB, vB = 0.0, v0v, 0.0, v0v
    t = 0.0; times = []; impulse = 0.0; slide = 0.0; first = None; d1 = None; a_after = None; t1 = None; v1 = None
    for k in range(ncol):
        # 衝突（C の速度だけ反転）
        times.append(t); impulse += 2*Mv*abs(vC); vC = -vC
        # すべり中
        f = muv*mv*gv
        def rhs(tt, y): return [y[1], f/Mv, y[3], -f/mv]
        same = lambda tt, y: y[3] - y[1]; same.terminal = True
        hit = lambda tt, y: y[0] - 1e-300; hit.terminal = True; hit.direction = 1
        s = solve_ivp(rhs, [0, 1e3], [xC, vC, xB, vB], events=[same, hit], rtol=1e-12, atol=1e-14)
        assert len(s.t_events[1]) == 0, 'すべり中に壁に当たった'
        y = s.y_events[0][0]; ts = s.t_events[0][0]
        if k == 0: t1, v1, d1, a_after = ts, y[1], -y[0], (f/Mv, -f/mv)
        slide += (y[2] - xB) - (y[0] - xC)
        xC, vC, xB, vB = y; t += ts
        if vC <= 1e-9*v0v: break
        dt = -xC/vC; xB += vB*dt; xC = 0.0; t += dt
    return dict(times=np.array(times), t1=t1, v1=v1, d1=d1, a=a_after, I=impulse, D=slide)
vals = dict(m=2.6, M=1.1, mu=0.35, g=9.8, v0=1.7)
r = simulate(*vals.values())
T = np.diff(r['times'])
print('T1', T[0], ' ratio', T[1]/T[0], (2.6-1.1)/(2.6+1.1), ' Tinf', r['times'][-1], ' I', r['I'], ' D', r['D'])
Tinf_fn = lambda d: simulate(*[float(d[s]) for s in (m, M, mu, g, v0)])['times'][-1]
assert abs(T[2]/T[1] - (2.6-1.1)/(2.6+1.1)) < 1e-6
# m ≦ M では1回だけ
assert len(simulate(1.0, 1.0, 0.3, 9.8, 1.0)['times']) == 1 and len(simulate(0.8, 1.5, 0.3, 9.8, 1.0)['times']) == 1

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cache = {}
def S(fn):
    def f(d):
        k = tuple(float(d[s]) for s in (m, M, mu, g, v0))
        if k not in cache: cache[k] = simulate(*k)
        return fn(cache[k], d)
    return f
nn = 3
T1s = sp.symbols('T1')
_v = [{m: 2.6, M: 1.1, mu: 0.35, g: 9.8, v0: 1.7, n: nn}, {m: 5.3, M: 0.9, mu: 0.6, g: 9.8, v0: 0.8, n: nn}]
for d in _v: d[T1s] = float(np.diff(simulate(*[float(d[q]) for q in (m, M, mu, g, v0)])['times'])[0])
check(__file__, [('1', 'a_B', S(lambda r, d: r['a'][1])), ('1', 'a_C', S(lambda r, d: r['a'][0])), ('1', 't_1', S(lambda r, d: r['t1'])),
                 ('1', 'v_1', S(lambda r, d: r['v1'])), ('2', 'd_1', S(lambda r, d: r['d1'])), ('2', 'T_1', S(lambda r, d: np.diff(r['times'])[0])),
                 ('3', 'T_n', S(lambda r, d: np.diff(r['times'])[nn-1])), ('3', 'T_∞', S(lambda r, d: r['times'][-1])),
                 ('4', 'I', S(lambda r, d: r['I'])), ('4', 'D', S(lambda r, d: r['D'])), ('5', '回数', 1)], vals=_v, tol=1e-5)

# PHY-NEW-020 角柱に巻き付く糸：糸を非常に硬いばねとして，小物体の運動方程式を数値積分する（支点は糸が辺に沿うたびに次の角へ）
import sys, pathlib, math
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run_square(a=1.0, v0=1.0, m=1.0, ks=4e5):
    corners = [(0, 0), (0, a), (-a, a), (-a, 0)]          # A, B, C, D（反時計回りに巻き付く）
    nxt = [(0, 1), (-1, 0), (0, -1), (1, 0)]               # 各支点で糸が次の辺に沿う向き
    r0 = 4 * a + m * v0**2 / (ks * 4 * a)                 # はじめから円運動の伸び
    y = np.array([r0, 0, 0, v0]); t = 0.0; out = []
    for k in range(4):
        px, py = corners[k]; free = 4 * a - k * a
        def f(_, u):
            dx, dy = u[0] - px, u[1] - py; r = math.hypot(dx, dy); T = ks * max(r - free, 0)
            return [u[2], u[3], -T * dx / (r * m), -T * dy / (r * m)]
        ev = lambda _, u: nxt[k][0] * (u[1] - py) - nxt[k][1] * (u[0] - px)   # 糸が次の辺の向きに並んだ
        ev.terminal = True; ev.direction = 1
        tq = []
        s = solve_ivp(f, [0, 50], y, events=ev, rtol=1e-9, atol=1e-11, max_step=2e-3, dense_output=True)
        ts = np.linspace(0, s.t[-1], 4001); U = s.sol(ts)
        Tm = np.mean([ks * max(math.hypot(U[0, i] - px, U[1, i] - py) - free, 0) for i in range(len(ts))])
        t += s.t[-1]; y = s.y[:, -1]
        out.append((t, Tm, math.hypot(y[2], y[3])))
    return out

R = run_square(); print(R)
times = [r[0] for r in R]; tens = [r[1] for r in R]
assert all(abs(r[2] - 1) < 1e-3 for r in R)                  # 速さは変わらない
cache = {}
def sq(s):
    key = (s['a'], s['v_0'], s['m'])
    if key not in cache: cache[key] = run_square(s['a'], s['v_0'], s['m'], ks=4e5 * s['m'] * s['v_0']**2 / s['a']**2)
    return cache[key]
# 円柱（半径 2a/π）：dφ/dt = v0/l, l = 4a − Rφ を積分
def t_cyl(a, v0):
    Rc = 2 * a / math.pi
    ev = lambda t, u: 4 * a - Rc * u[0] - 1e-4 * a; ev.terminal = True   # 残り 1e-4 a の部分の時間は 1e-8 程度で無視できる
    s = solve_ivp(lambda t, u: [v0 / max(4 * a - Rc * u[0], 1e-12)], [0, 100], [0.0], events=ev, rtol=1e-10, atol=1e-12)
    return s.t_events[0][0]
vals = [{'a': 1.0, 'v_0': 1.0, 'm': 1.0}, {'a': 0.7, 'v_0': 1.3, 'm': 2.0}]
check(__file__, [
    ('1', 'T_1', lambda s: sq(s)[0][1]), ('1', 't_1', lambda s: sq(s)[0][0]),
    ('2', '張力の比', tens[1] / tens[0]), ('2', 't_2', lambda s: sq(s)[3][0]),
    ('3', 't_3', lambda s: sq(s)[2][0]), ('3', '速さ', lambda s: sq(s)[2][2]),
    ('5', 't', lambda s: t_cyl(s['a'], s['v_0'])),
], vals=vals, tol=3e-3)

# PHY-NEW-027 一定の張力で引かれる小物体：運動方程式を数値積分して，O での速さ・折り返し点・周期を求める
import sys, pathlib, math
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def motion(m, F, H, x0):
    f = lambda t, u: [u[1], -F * u[0] / (m * math.hypot(H, u[0]))]
    eO = lambda t, u: u[0]; eO.terminal = False; eO.direction = -1
    eV = lambda t, u: u[1]; eV.direction = 1                     # 反対側で止まる（速度が負から 0 へ）
    s = solve_ivp(f, [0, 200 * math.sqrt(m * H / F)], [x0, 0.0], events=[eO, eV], rtol=1e-11, atol=1e-12, max_step=0.05 * math.sqrt(m * H / F))
    uO = abs(s.y_events[0][0][1]); xturn = abs(s.y_events[1][0][0]); half = s.t_events[1][0]
    return uO, xturn, 2 * half

def N(m, g, F, H, x): return m * g - F * H / math.hypot(H, x)
uO, xt, Tbig = motion(2.0, 8.0, 3.0, 4.0)
_, _, Tsmall = motion(2.0, 8.0, 3.0, 1e-3)
print(uO, xt, Tbig, Tsmall)
assert Tbig > Tsmall * 1.05                     # (5) 大きな振幅の方が長い
vals = [{'m': 2.0, 'g': 9.8, 'F': 8.0, 'H': 3.0, 'x': 1.3, 'x_0': 4.0}, {'m': 0.7, 'g': 9.8, 'F': 2.1, 'H': 1.4, 'x': 2.2, 'x_0': 0.9}]
acc = lambda s: abs(-s['F'] * s['x'] / (s['m'] * math.hypot(s['H'], s['x'])))
check(__file__, [
    ('1', 'N', lambda s: N(s['m'], s['g'], s['F'], s['H'], s['x'])), ('1', '加速度の大きさ', acc),
    ('2', 'u_0', lambda s: motion(s['m'], s['F'], s['H'], s['x_0'])[0]), ('2', 'u_0 の値', uO),
    ('3', '距離', xt),
    ('4', 'T', lambda s: motion(s['m'], s['F'], s['H'], 1e-3 * s['H'])[2]), ('4', 'T の値', round(Tsmall, 1)),
    ('5', 'l', lambda s: s['g'] * (motion(s['m'], s['F'], s['H'], 1e-3 * s['H'])[2] / (2 * math.pi))**2),
], vals=vals, tol=1e-5)

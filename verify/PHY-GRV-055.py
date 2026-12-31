# PHY-GRV-055：放物線軌道の彗星．近日点から運動方程式を数値積分して r=R0 での速度ベクトルを求め，地球の速度との差をとる
import sys, pathlib, math
import numpy as np
from scipy.integrate import solve_ivp
def cross(GM, q, R0):
    vp = math.sqrt(2*GM/q)                                   # 放物線：近日点で E=0
    ev = lambda t, y: math.hypot(y[0], y[1]) - R0; ev.terminal = True; ev.direction = 1
    f = lambda t, y: [y[2], y[3], -GM*y[0]/math.hypot(y[0], y[1])**3, -GM*y[1]/math.hypot(y[0], y[1])**3]
    s = solve_ivp(f, (0, 1e4), [q, 0, 0, vp], events=ev, rtol=1e-12, atol=1e-14)
    x, y, vx, vy = s.y_events[0][0]
    return vp, np.array([x, y]), np.array([vx, vy])
def rel(GM, q, R0, pro=True):
    vp, P, V = cross(GM, q, R0)                              # 彗星は反時計回り（順行の地球も反時計回り）
    vE = math.sqrt(GM/R0)*np.array([-P[1], P[0]])/R0
    if not pro: vE = -vE
    return np.linalg.norm(V - vE), V, vE
def impact(u, vesc):                                         # 地球に向かってまっすぐ落ちる運動を数値積分（GM_E=R_E=1 の単位）
    GMe = vesc**2/2; r0 = 1e6
    f = lambda t, y: [y[1], -GMe/y[0]**2]
    v0 = u                                                   # 十分遠方（r0=1e6 R_E）で速さ u
    ev = lambda t, y: y[0] - 1; ev.terminal = True
    s = solve_ivp(f, (0, 1e9), [r0, -v0], events=ev, rtol=1e-12, atol=1e-12)
    return abs(s.y_events[0][0][1])
sets = [dict(G=1.3, M=0.9, q=0.35, R_0=1.1), dict(G=0.6, M=2.5, q=1.2, R_0=1.5)]
for s in sets:
    GM = s['G']*s['M']; s['v_E'] = math.sqrt(GM/s['R_0'])
    vp, P, V = cross(GM, s['q'], s['R_0']); t = np.array([-P[1], P[0]])/s['R_0']
    s['_vp'], s['_vc'], s['_cg'] = vp, np.linalg.norm(V), (V @ t)/np.linalg.norm(V)
    s['_u'] = rel(GM, s['q'], s['R_0'])[0]
GM, R0 = 1.0, 1.0
u_pro, u_ret = rel(GM, 0.5, R0)[0], rel(GM, 0.5, R0, False)[0]
V_pro = float(f'{impact(30*u_pro, 11):.2g}'); V_ret = float(f'{impact(30*u_ret, 11):.2g}')
lim1 = rel(GM, R0*(1-1e-9), R0)[0]; lim0 = rel(GM, 1e-7, R0)[0]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'v_p', lambda s: s['_vp']), ('1', 'v_c', lambda s: s['_vc']), ('2', 'cosγ', lambda s: s['_cg']),
                 ('3', '順行の u', lambda s: u_pro*s['v_E']), ('3', '逆行の u', lambda s: u_ret*s['v_E']),
                 ('4', '順行', V_pro), ('4', '逆行', V_ret),
                 ('5', 'u', lambda s: s['_u']), ('5', 'q→R_0 の u', lambda s: lim1*s['v_E']), ('5', 'q→0 の u', lambda s: lim0*s['v_E'])],
      vals=sets, tol=2e-4)

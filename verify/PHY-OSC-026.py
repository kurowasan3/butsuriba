# 動くベルト上のばね付き物体：すべり／一緒に動く の切り替えをイベントで追う数値積分で照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m, k, g, mu, mup, V = sp.symbols("m k g mu mu' V", positive=True)
w = sp.sqrt(k / m)
xc = sp.solve(-k * sp.Symbol('x') + mup * m * g, sp.Symbol('x'))[0]
xs = mu * m * g / k
xr = 2 * xc - xs
Vth = xc * w
dl = xs - xc
Vv = dl * w
A = sp.sqrt(dl**2 + (Vv / w)**2)
ph0 = sp.atan2(-Vv / (A * w), dl / A); ph1 = sp.atan2(-Vv / (A * w), -dl / A) + 2 * sp.pi
T1 = (xs - xr) / Vv + (ph1 - ph0) / w
Q = mup * m * g * (Vv * (ph1 - ph0) / w + (xs - xr))

def sim(mv, kv, gv, muv, mupv, Vb, Tend):
    st = 'slip'; y = [0.0, 0.0]; t0 = 0.0; log = []; heat = 0.0; motor = 0.0
    while t0 < Tend:
        if st == 'slip':
            f = lambda t, y: [y[1], (-kv * y[0] + mupv * mv * gv) / mv, mupv * mv * gv * (Vb - y[1]), mupv * mv * gv * Vb]
            ev = lambda t, y: y[1] - Vb; ev.terminal = True; ev.direction = 1
            r = solve_ivp(f, [t0, Tend], y + [0, 0], events=ev, rtol=1e-12, atol=1e-14, max_step=0.01)
            heat += r.y[2, -1]; motor += r.y[3, -1]
            if r.status != 1: return log, r, heat, motor
            t0 = r.t_events[0][0]; y = [r.y_events[0][0][0], Vb]; log.append(('stick', t0, y[0])); st = 'stick'
        else:
            ts = (muv * mv * gv / kv - y[0]) / Vb
            motor += kv / 2 * ((y[0] + Vb * ts)**2 - y[0]**2)
            t0 += ts; y = [muv * mv * gv / kv, Vb]; log.append(('slip', t0, y[0])); st = 'slip'
    return log, None, heat, motor
mv, kv, gv, muv, mupv = 1.0, 25.0, 9.8, 0.5, 0.3
s = {m: mv, k: kv, g: gv, mu: muv, mup: mupv}
vth = float(Vth.subs(s))
log, r, *_ = sim(mv, kv, gv, muv, mupv, vth * 1.01, 10)
assert not log and abs(r.y[0].max() - 2 * float(xc.subs(s))) < 1e-6       # すべり続ける：0〜2x_c
log, r, *_ = sim(mv, kv, gv, muv, mupv, vth * 0.99, 10)
assert log and log[0][0] == 'stick'
Vb = float(Vv.subs(s))
log, r, heat, motor = sim(mv, kv, gv, muv, mupv, Vb, 30)
sticks = [e for e in log if e[0] == 'stick'][1:]; slips = [e for e in log if e[0] == 'slip']
assert all(abs(e[2] - float(xr.subs(s))) < 1e-7 for e in sticks) and all(abs(e[2] - float(xs.subs(s))) < 1e-9 for e in slips)
per = np.diff([e[1] for e in sticks])
assert abs(per - float(T1.subs(s))).max() < 1e-7
# 1周期分の発熱とモーターの仕事（2回目以降のくり返し）
i0 = [i for i, e in enumerate(log) if e[0] == 'stick'][1]; t_a = log[i0][1]; t_b = log[i0 + 2][1]
la, ra, ha, ma = sim(mv, kv, gv, muv, mupv, Vb, t_a + 1e-12)
lb, rb, hb, mb = sim(mv, kv, gv, muv, mupv, Vb, t_b + 1e-12)
assert abs((hb - ha) - float(Q.subs(s))) < 1e-6 and abs((mb - ma) - float(Q.subs(s))) < 1e-6

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 1.3, k: 40, g: 9.8, mu: 0.6, mup: 0.35}, {m: 0.4, k: 7, g: 9.8, mu: 0.45, mup: 0.2}]
check(__file__, [('1', 'x_c', xc), ('1', 'T_0', 2 * sp.pi / w), ('2', '振幅', xc), ('3', 'x_s', xs), ('3', 'x_r', xr),
                 ('4', 'T_1', T1), ('5', 'Q', Q)], vals=[{**v, sp.Symbol('omega'): float(sp.sqrt(v[k] / v[m]))} for v in vals])

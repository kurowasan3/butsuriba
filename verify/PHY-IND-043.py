# PHY-IND-043: 磁場の領域に横から入る超伝導の輪．回路の式 L dI/dt = -dΦ外/dt と運動方程式を同時に数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m, L, B, l, w, v0, x = sp.symbols('m L B l w v_0 x', positive=True)
P = dict(m=.03, L=2e-6, B=.4, l=.05, w=.08)
Om = P['B']*P['l']/np.sqrt(P['m']*P['L'])

def run(Bfun, x0, v_0, I0, T, held_until=0.0):
    def rhs(t, y):
        xx, vv, I = y
        Bt = Bfun(t); dB = (Bfun(t + 1e-7) - Bfun(t - 1e-7))/2e-7
        inside = min(max(xx, 0.0), P['w'])               # 磁場中にある横の長さ
        dPhi = l_ = P['l']*(Bt*(vv if 0 < xx < P['w'] else 0.0) + dB*inside)
        dI = -dPhi/P['L']
        Fx = I*P['l']*Bt*(1.0 if 0 < xx < P['w'] else 0.0)   # 反時計回りを正：前の辺の力は +x
        if t < held_until: return [0.0, 0.0, dI]
        return [vv, Fx/P['m'], dI]
    return solve_ivp(rhs, [0, T], [x0, v_0, I0], max_step=T/20000, rtol=1e-10, atol=1e-13, dense_output=True)

# (1)(2)：入りきらない場合
vv0 = 0.5*P['w']*Om
s = run(lambda t: P['B'], -0.01, vv0, 0.0, 0.01/vv0 + 1.2*np.pi/Om + 0.01/vv0)
xm = s.y[0].max(); i = np.argmax(s.y[0])
assert abs(xm/(vv0/Om) - 1) < 1e-4
assert abs(abs(s.y[2, i])/(P['B']*P['l']*xm/P['L']) - 1) < 1e-4
assert abs(s.y[1, -1] + vv0) < 1e-5*vv0                   # 速さ v0 ではね返る
tin = s.t[(s.y[0] > 0)]; assert abs((tin[-1] - tin[0])/(np.pi/Om) - 1) < 2e-3
# (3)：全部入る場合
vv0 = 1.3*P['w']*Om
s = run(lambda t: P['B'], -0.01, vv0, 0.0, 0.01/vv0 + 3*P['w']/vv0)
v1 = np.sqrt(vv0**2 - (P['B']*P['l']*P['w'])**2/(P['m']*P['L']))
assert abs(s.y[1, -1]/v1 - 1) < 1e-5
# (4)：押さえたまま B → 3B/2，はなして単振動
Tr = 1.0; Tend = Tr + 3*2*np.pi/(1.5*Om)
Bf = lambda t: P['B']*(1 + 0.5*min(max(t, 0), Tr)/Tr)
s = run(Bf, P['w']/2, 0.0, 0.0, Tend, held_until=Tr)
k = s.t > Tr + 1e-6
F0n = abs(s.sol(Tr)[2])*P['l']*1.5*P['B']
assert abs(s.y[0][k].min()/(P['w']/6) - 1) < 1e-4 and abs(s.y[0][k].max()/(P['w']/2) - 1) < 1e-6
xs = s.y[0][k] - P['w']/3; ts = s.t[k]
up = ts[1:][(xs[:-1] < 0) & (xs[1:] >= 0)]
Tn = np.mean(np.diff(up)); assert abs(Tn/(2*np.pi/(1.5*Om)) - 1) < 1e-3

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: .03, L: 2e-6, B: .4, l: .05, w: .08, v0: 9.0, x: .03}, {m: 1.3, L: .7, B: 1.9, l: .37, w: 1.1, v0: 2.3, x: .4}]
Omg = B*l/sp.sqrt(m*L)
check(__file__, [('1', '|I|', B*l*x/L), ('2', 'F', B**2*l**2*x/L), ('2', 'x_m', v0/Omg), ('2', '時間', sp.pi/Omg),
                 ('3', 'v_c', w*Omg), ('3', 'v_1', sp.sqrt(v0**2 - (B*l*w)**2/(m*L))),
                 ('4', 'F_0', (B*l*w/2 - sp.Rational(3, 2)*B*l*w/2)/L*(-1)*l*sp.Rational(3, 2)*B), ('4', 'xの最小値', w/6), ('4', 'xの最大値', w/2),
                 ('4', '周期', 2*sp.pi/(sp.Rational(3, 2)*Omg))], vals=vals)
assert abs(F0n/float((3*B**2*l**2*w/(8*L)).subs({B: P['B'], l: P['l'], w: P['w'], L: P['L']})) - 1) < 1e-6
print('OK')

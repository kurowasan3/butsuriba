# PHY-MOM-028 検算：棒でつないだ2小球の一端に小球が弾性衝突
# (a) 衝突：P→A の撃力 J（x 方向）と棒の撃力 K（棒の方向 y）を未知数とし，運動量・エネルギー・棒の長さ一定の条件で解く
# (b) 衝突後：棒の張力を拘束条件から求めながら2質点の運動方程式を数値積分
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m, v, a, t, lam = sp.symbols('m v a t lambda', positive=True)
J, K, vP = sp.symbols('J K vP')
def collide(mB):
    vAx, vAy, vBy = J/m, K/m, -K/mB              # A は x に J，y に K．B は y に -K
    sol = sp.solve([sp.Eq(vAy, vBy),               # 棒の長さ一定（y 方向の相対速度 0）
                    sp.Eq(m*v, m*vP + m*vAx),
                    sp.Eq(m*v**2, m*vP**2 + m*(vAx**2 + vAy**2) + mB*vBy**2)], [J, K, vP], dict=True)
    s = [d for d in sol if d[J] != 0][0]
    return s[vP], vAx.subs(s), sp.sqrt(vAy.subs(s)**2 + 0)  # P, A の x 速度, B の速さ（|vBy|）
vPs, vAs, vBs = collide(2*m)
print('after collision P', vPs, 'A', vAs, 'B', vBs)

def run(mA, mB, vv, aa, tend):
    L = 3*aa
    def rhs(tt, y):
        rA, rB, uA, uB = y[0:2], y[2:4], y[4:6], y[6:8]
        d = rB - rA; dd = uB - uA
        l = dd @ dd / (d @ d * (1/mA + 1/mB))
        return np.r_[uA, uB, l*d/mA, -l*d/mB]
    sol = solve_ivp(rhs, [0, tend], [0, 0, 0, L, vv, 0, 0, 0], rtol=1e-11, atol=1e-12, dense_output=True, max_step=tend/4000)
    return sol
vv, aa, mm = 1.3, 0.7, 0.9
sol = run(mm, 2*mm, vv, aa, 3*6*np.pi*aa/vv)
ts = np.linspace(0, 3*6*np.pi*aa/vv, 20001)
Y = sol.sol(ts)
uB = Y[6:8]; speedB = np.hypot(*uB)
G = (mm*Y[4:6] + 2*mm*Y[6:8]) / (3*mm)
d = Y[2:4] - Y[0:2]; dd = Y[6:8] - Y[4:6]
tension = mm*2*mm/(3*mm) * np.sum(dd*dd, 0) / np.sqrt(np.sum(d*d, 0))
om = np.abs(d[0]*dd[1] - d[1]*dd[0]) / np.sum(d*d, 0)
print('VG', G[0].mean(), ' omega', om.mean(), ' T', tension.mean(), ' vmax', speedB.max())
iz = [i for i in range(1, len(ts)-1) if speedB[i] < speedB[i-1] and speedB[i] <= speedB[i+1]]
print('rest times', ts[iz], ' expected', [6*np.pi*aa/vv*N for N in (1, 2, 3)])
Kg = 0.5*3*mm*np.sum(G[:, 0]**2); KA = 0.5*mm*np.sum((Y[4:6, 0]-G[:, 0])**2); KB = 0.5*2*mm*np.sum((Y[6:8, 0]-G[:, 0])**2)
print('Kr/KG', (KA+KB)/Kg)
fx = sp.lambdify(t, ((v/3)*(1-sp.cos(v*t/(3*a)))).subs({v: vv, a: aa}))
assert np.max(np.abs(uB[0] - fx(ts))) < 1e-6 and np.max(np.abs(uB[1] + vv/3*np.sin(vv*ts/(3*aa)))) < 1e-6
for N, i in zip((1, 2), iz[:2]):
    assert abs(ts[i] - 6*np.pi*aa/vv*N) < 2*(ts[1]-ts[0])
# (5) B の質量 λm：角速度と B が静止すること
for lv in (0.3, 4.0):
    s5 = run(mm, lv*mm, vv, aa, 6*np.pi*aa/vv*1.0001)
    y = s5.y[:, -1]; d = y[2:4]-y[0:2]; dd = y[6:8]-y[4:6]
    om5 = abs(d[0]*dd[1]-d[1]*dd[0])/(d@d)
    yy = s5.sol(6*np.pi*aa/vv)
    print('lambda', lv, 'omega', om5, vv/(3*aa), ' B speed at 6πa/v', np.hypot(*yy[6:8]))
    assert abs(om5 - vv/(3*aa)) < 1e-6 and np.hypot(*yy[6:8]) < 1e-5

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v = [{m: 0.9, v: 1.3, a: 0.7, t: 2.2}, {m: 2.1, v: 0.6, a: 1.9, t: 13.0}]
num = lambda arr_fn: arr_fn
vals0 = {m: mm, v: vv, a: aa}
check(__file__, [('1', 'P の速さ', sp.Abs(vPs)), ('1', 'A の速さ', vAs), ('1', 'B の速さ', vBs),
                 ('2', 'V_G', m*v/(3*m)), ('2', 'ω', (v - v/3)/(2*a)), ('2', 'T', (2*m*m/(3*m))*v**2/(3*a)),
                 ('3', 'v_Bx', v/3 - (v/3)*sp.cos(v*t/(3*a))), ('3', 'v_By', -(v/3)*sp.sin(v*t/(3*a))), ('3', 'v_max', 2*v/3),
                 ('4', 'K_r/K_G', 2), ('5', 'ω′', v/(3*a))], vals=_v)
# 数値積分の値（vals0）との一致
assert abs(G[0].mean() - vv/3) < 1e-8 and abs(om.mean() - vv/(3*aa)) < 1e-6 and abs(tension.mean() - 2*mm*vv**2/(9*aa)) < 1e-6
assert abs(speedB.max() - 2*vv/3) < 1e-6 and abs((KA+KB)/Kg - 2) < 1e-9

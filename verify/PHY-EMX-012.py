# プラズマ電流の磁気レンズ：3次元のローレンツ力で陽子の軌道を数値積分し，曲がる角・焦点・長い管で軸と交わる距離を直接求める
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def Bfield(pos, mu0, I, a):
    x, y, z = pos; r = np.hypot(x, y)
    Bm = mu0*I*r/(2*np.pi*a**2)            # アンペールの法則（内側の電流 I r^2/a^2）
    return np.array([-y, x, 0.0])/max(r, 1e-300)*Bm   # 右向き（+z）の電流のまわりの向き
def fly(q, m, p, mu0, I, a, L, r0):
    v = p/m
    def f(t, s):
        pos, vel = s[:3], s[3:]
        B = Bfield(pos, mu0, I, a) if 0 <= pos[2] <= L else np.zeros(3)
        return np.concatenate([vel, q/m*np.cross(vel, B)])
    ev = lambda t, s: s[2] - L; ev.terminal = True
    s = solve_ivp(f, (0, 10*L/v), [r0, 0, 0, 0, 0, v], events=ev, rtol=1e-11, atol=1e-14)
    return s.y_events[0][0]
# 短い管：曲がる角と焦点（r によらないこと）
q, m, mu0, I, a = 1.3, 0.7, 0.9, 2.0, 1.1
p = 50.0; L = 0.05
fs = []
for r0 in [0.1, 0.4, 0.8]:
    st = fly(q, m, p, mu0, I, a, L, r0); x, vx, vz = st[0], st[3], st[5]
    th = -vx/vz; fs.append(x/th)
    assert abs(th - q*mu0*I*L*r0/(2*np.pi*a**2*p))/th < 5e-3
print('f', fs, 2*np.pi*a**2*p/(q*mu0*I*L))
assert max(fs)/min(fs) - 1 < 1e-2
# 長い管：r が 0 になる z（入口の r によらない）
K = q*mu0*I/(2*np.pi*a**2*p)
def zcross(r0):
    v = p/m
    def f(t, s):
        B = Bfield(s[:3], mu0, I, a); return np.concatenate([s[3:], q/m*np.cross(s[3:], B)])
    ev = lambda t, s: s[0]; ev.terminal = True; ev.direction = -1
    s = solve_ivp(f, (0, 100/v), [r0, 0, 0, 0, 0, v], events=ev, rtol=1e-11, atol=1e-14)
    return s.y_events[0][0][2]
zc = [zcross(r0) for r0 in [0.01, 0.05]]
print('z_cross', zc, np.pi/(2*np.sqrt(K)))
assert abs(zc[0] - np.pi/(2*np.sqrt(K)))/zc[0] < 1e-3
# 数値
mu0n, In, an, ln, qn, pn = 4*np.pi*1e-7, 5.0e2, 1.0e-3, 1.0e-2, 1.6e-19, 2.0e-20
Ban = mu0n*In/(2*np.pi*an); fn = 2*np.pi*an**2*pn/(qn*mu0n*In*ln)
sets = [dict(mu_0=0.9, I=2.0, r=0.3, a=1.1, q=1.3, v=0.8, p=50.0, l=0.05, K=3.0), dict(mu_0=1.7, I=0.6, r=0.2, a=0.5, q=0.4, v=2.1, p=3.0, l=0.3, K=0.7)]
check(__file__, [
 ('1', 'B', lambda s: np.linalg.norm(Bfield((s['r'], 0, 0), s['mu_0'], s['I'], s['a']))),
 ('1', 'F', lambda s: s['q']*s['v']*np.linalg.norm(Bfield((s['r'], 0, 0), s['mu_0'], s['I'], s['a']))),
 ('2', 'θ', lambda s: s['q']*s['mu_0']*s['I']*s['l']*s['r']/(2*np.pi*s['a']**2*s['p'])),
 ('2', 'f', lambda s: 2*np.pi*s['a']**2*s['p']/(s['q']*s['mu_0']*s['I']*s['l'])),
 ('3', 'B_a', Ban), ('3', 'f', fn),
 ('4', 'ℓ_0', lambda s: np.pi/(2*np.sqrt(s['K']))),
], vals=sets, tol=1e-6)

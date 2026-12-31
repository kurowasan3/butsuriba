# PHY-GRV-068：(1)(2) は接線力を加えた軌道の数値積分，(3) はベクトルの直接計算，(4) は制限三体問題（回転座標系の厳密な運動方程式）の数値積分で確かめる
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def kepler_push(GM, a, f, norb=3):
    n = np.sqrt(GM/a**3)
    def rhs(t, y):
        x, yy, vx, vy = y; r = np.hypot(x, yy); v = np.hypot(vx, vy)
        return [vx, vy, -GM*x/r**3 + f*vx/v, -GM*yy/r**3 + f*vy/v]
    T = 2*np.pi/n; ts = np.linspace(0, norb*T, 3001)
    s = solve_ivp(rhs, [0, ts[-1]], [a, 0, 0, n*a], t_eval=ts, rtol=1e-12, atol=1e-14)
    th = np.unwrap(np.arctan2(s.y[1], s.y[0])); phi = th - n*ts             # 惑星（角速度 n）に対する角
    r = np.hypot(s.y[0], s.y[1])
    # 平均の変化：1周ごとの平均をとる（周期的なゆらぎを消す）
    k = 1000
    rm = [r[i*k:(i+1)*k].mean() for i in range(norb)]; tm = [ts[i*k:(i+1)*k].mean() for i in range(norb)]
    pm = [phi[i*k:(i+1)*k].mean() for i in range(norb)]
    drdt = np.polyfit(tm, rm, 1)[0]; acc = 2*np.polyfit(tm, pm, 2)[0]
    return drdt, acc

def f_vec(G, m, a, ph):          # 太陽から見た小天体への（惑星の引力＋慣性力）の接線成分
    P = np.array([a, 0.0]); S = a*np.array([np.cos(ph), np.sin(ph)])
    d = P - S; F = G*m*d/np.linalg.norm(d)**3 - G*m*P/a**3
    return F @ np.array([-np.sin(ph), np.cos(ph)])

def libration(mu, x0=0.004):     # 回転座標系（単位：a=1, n=1, 全質量=1）。L4 から角を x0 ずらして放す
    def rhs(t, s):
        x, y, vx, vy = s
        r1 = np.hypot(x+mu, y); r2 = np.hypot(x-1+mu, y)
        ax = 2*vy + x - (1-mu)*(x+mu)/r1**3 - mu*(x-1+mu)/r2**3
        ay = -2*vx + y - (1-mu)*y/r1**3 - mu*y/r2**3
        return [vx, vy, ax, ay]
    ph = np.pi/3 + x0
    s0 = [np.cos(ph) - mu, np.sin(ph), 0, 0]
    tl = 2*np.pi*np.sqrt(4/(27*mu))
    ev = lambda t, s: np.arctan2(s[1], s[0]+mu) - np.pi/3; ev.direction = 1
    s = solve_ivp(rhs, [0, 2.6*tl], s0, rtol=1e-11, atol=1e-13, events=[ev], method='DOP853')
    te = s.t_events[0]
    return (te[2]-te[1])/(2*np.pi) if len(te) >= 3 else (te[1]-te[0])/(2*np.pi)   # 単位：公転周期

def R1(v):
    GM = v['n']**2*v['a']**3; return kepler_push(GM, v['a'], v['f'])
V = [dict(n=0.8, a=1.3, f=3e-7, δ=1.1e-7, G=1.0, m=1e-5, M=1.0, φ=0.9, T=1.7),
     dict(n=1.4, a=0.7, f=5e-7, δ=-0.6e-7, G=0.6, m=2e-5, M=1.0, φ=2.3, T=0.6)]
RES = {v['n']: (R1(v), libration(v['m']/v['M'])) for v in V}
mu12 = libration(1/972, x0=0.002)
print('T_L/T（数値，m/M=1/972）=', mu12, '  式：12')
assert abs(f_vec(1, 1, 1, np.pi/3)) < 1e-12 and abs(f_vec(1, 1, 1, np.pi)) < 1e-12
# (5) φ=π の不安定：回転座標系で φ=π+0.001 から放すと，ずれは振動せずに大きくなる
def drift(mu, x0=1e-3, tmax=200.0):
    def rhs(t, s):
        x, y, vx, vy = s; r1 = np.hypot(x+mu, y); r2 = np.hypot(x-1+mu, y)
        return [vx, vy, 2*vy + x - (1-mu)*(x+mu)/r1**3 - mu*(x-1+mu)/r2**3, -2*vx + y - (1-mu)*y/r1**3 - mu*y/r2**3]
    ph = np.pi + x0; r0 = 1 + 5*mu/12             # L3 の付近の半径（ほぼ1）
    s = solve_ivp(rhs, [0, tmax], [r0*np.cos(ph)-mu, r0*np.sin(ph), 0, 0], rtol=1e-11, atol=1e-13, method='DOP853', dense_output=True)
    return [abs(np.arctan2(s.sol(t)[1], s.sol(t)[0]+mu) % (2*np.pi) - np.pi) for t in (0, tmax/2, tmax)]
dd = drift(1e-3); print('φ=π からのずれ', dd); assert max(dd[1:]) > 50*dd[0]
check(__file__, [
    ('1', 'rの変化率', lambda v: RES[v['n']][0][0]),
    ('1', '角速度の変化', lambda v: np.sqrt(v['n']**2*v['a']**3/(v['a']+v['δ'])**3) - v['n']),
    ('2', '角加速度', lambda v: RES[v['n']][0][1]),
    ('3', 'f', lambda v: f_vec(v['G'], v['m'], v['a'], v['φ'])),
    ('4', 'T_L', lambda v: RES[v['n']][1]*v['T']),
    ('4', 'T_L/T', float(f'{mu12:.2g}')),
], vals=V, tol=3e-3)

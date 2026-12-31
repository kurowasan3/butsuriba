# PHY-RIG-039：底面を細かい格子に分け，各部分の摩擦力を厳密な単位ベクトル（近似しない）で足し合わせ，運動を数値積分する
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

nr, nt = 80, 160
rr = (np.arange(nr) + 0.5)/nr; tt = (np.arange(nt) + 0.5)*2*np.pi/nt
Rg, Tg = np.meshgrid(rr, tt); X0, Y0 = Rg*np.cos(Tg), Rg*np.sin(Tg); dS0 = Rg*(1/nr)*(2*np.pi/nt)   # 単位円の格子

def forces(m, g, mu, a, v, w, kappa=0.0):
    X, Y, dS = a*X0, a*Y0, a*a*dS0
    p = (1 + kappa*X/a); p = p*m*g/np.sum(p*dS)                 # 押す力の分布（合計 mg）
    ux, uy = v - w*Y, w*X; n = np.hypot(ux, uy)
    fx, fy = -mu*p*dS*ux/n, -mu*p*dS*uy/n
    return fx.sum(), fy.sum(), (X*fy - Y*fx).sum()

def run(v):
    m, g, mu, a, v0, w0 = v['m'], v['g'], v['μ'], v['a'], v['v_0'], v['ω_0']
    def rhs(t, y):
        vv, w, th = y; fx, fy, N = forces(m, g, mu, a, vv, w)
        return [fx/m, N/(0.5*m*a*a), w]
    ev = lambda t, y: y[0] - v0/4; ev.terminal = True
    return solve_ivp(rhs, [0, v0/(mu*g)], [v0, w0, 0], events=[ev], rtol=1e-10, atol=1e-12, dense_output=True)

V = [dict(m=19.0, g=9.8, μ=0.01, a=0.14, v_0=2.5, ω_0=0.05, v=1.3, ω=0.04, k=0.3),
     dict(m=7.0, g=9.8, μ=0.02, a=0.10, v_0=1.8, ω_0=0.08, v=0.9, ω=0.07, k=0.6)]
RES = {}
for v in V:
    s = run(v); tv = (v['v_0'] - v['v'])/(v['μ']*v['g'])
    RES[v['m']] = (s.sol(tv)[1], s.y[2, -1])
check(__file__, [
    ('1', 'x成分', lambda v: forces(v['m'], v['g'], v['μ'], v['a'], v['v'], v['ω'])[0]),
    ('1', 'y成分', lambda v: forces(v['m'], v['g'], v['μ'], v['a'], v['v'], v['ω'])[1]),
    ('1', 'N', lambda v: -forces(v['m'], v['g'], v['μ'], v['a'], v['v'], v['ω'])[2]),
    ('2', 'ω', lambda v: RES[v['m']][0]),
    ('3', '回転角', lambda v: RES[v['m']][1]),
    ('5', '横向きの力', lambda v: -forces(v['m'], v['g'], v['μ'], v['a'], v['v'], v['ω'], v['k'])[1]),
    ('5', '曲率半径', lambda v: v['m']*v['v']**2/(-forces(v['m'], v['g'], v['μ'], v['a'], v['v'], v['ω'], v['k'])[1])),
], vals=V, tol=2e-3)

# 毛細管を上る液体：力のつり合い（慣性無視）の式を数値積分し，H/2 に達する時刻と，抵抗力による発熱 ∫ 8πη h v^2 dt を直接求める
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def run(gam, rho, g, r, eta, tend, h0=1e-9):
    def f(t, y):
        h = y[0]; v = (2*np.pi*r*gam - rho*np.pi*r**2*g*h)/(8*np.pi*eta*h)
        return [v, 8*np.pi*eta*h*v*v, 2*np.pi*r*gam*v]
    return solve_ivp(f, (0, tend), [h0, 0, 0], rtol=1e-11, atol=1e-16, dense_output=True, method='LSODA')
gam, rho, g, r, eta = 0.049, 1.0e3, 9.8, 0.50e-3, 0.49
Hst = brentq(lambda h: 2*np.pi*r*gam - rho*np.pi*r**2*g*h, 1e-6, 1)      # 静止の高さ
s = run(gam, rho, g, r, eta, 2000)
t1 = brentq(lambda t: s.sol(t)[0] - Hst/2, 1e-6, 1000)
k = rho*g*r**2/(8*eta); t0 = Hst/(8*k)
print('H', Hst, 't1', t1, 't0', t0, 'h(end)/H', s.y[0, -1]/Hst, 'Q/W', s.y[1, -1]/s.y[2, -1])
assert abs(s.y[1, -1]/s.y[2, -1] - 0.5) < 1e-3
def QW(sv):
    ss = run(sv['γ'], sv['ρ'], sv['g'], sv['r'], sv['η'], 1e4*sv['η']/(sv['ρ']*sv['g']*sv['r']**2)*2*sv['γ']/(sv['ρ']*sv['g']*sv['r']))
    return ss.y[1, -1], ss.y[2, -1]
def early(sv, t):
    ss = run(sv['γ'], sv['ρ'], sv['g'], 1e-30 if False else sv['r'], sv['η'], t)
    return ss.y[0, -1]
sets = [{'γ': 0.05, 'ρ': 1000.0, 'g': 9.8, 'r': 3e-4, 'η': 0.8, 'k': 0.002, 'H': 0.03, 'h': 0.01, 't': 0.5}, {'γ': 0.07, 'ρ': 800.0, 'g': 9.8, 'r': 5e-4, 'η': 1.5, 'k': 0.001, 'H': 0.05, 'h': 0.02, 't': 0.2}]
# (3) h<<H の式：重力を 0 にした場合の数値解と比べる
def h_nograv(sv):
    f = lambda t, y: [(2*np.pi*sv['r']*sv['γ'])/(8*np.pi*sv['η']*y[0])]
    return solve_ivp(f, (0, sv['t']), [1e-12], rtol=1e-11, atol=1e-16).y[0, -1]
def v_force(sv):   # k, H から η, γ を決め，力のつり合いから速さを求める
    rr, rh, gg = sv['r'], sv['ρ'], sv['g']; et = rh*gg*rr**2/(8*sv['k']); ga = rh*gg*rr*sv['H']/2
    return (2*np.pi*rr*ga - rh*np.pi*rr**2*gg*sv['h'])/(8*np.pi*et*sv['h'])
check(__file__, [('1', 'H', lambda sv: brentq(lambda h: 2*np.pi*sv['r']*sv['γ'] - sv['ρ']*np.pi*sv['r']**2*sv['g']*h, 1e-9, 10)), ('1', 'Hの値', Hst*100),
                 ('2', 'W', lambda sv: QW(sv)[1]), ('2', 'Q', lambda sv: QW(sv)[0]),
                 ('3', 'v', v_force), ('3', 'h', h_nograv),
                 ('4', 't_1', t1), ('4', 't_0', t0)], vals=sets, tol=1e-2)

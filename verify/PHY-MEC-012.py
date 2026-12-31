# 円錐面上の小物体：母線に沿う距離 s と方位角 φ のラグランジュ方程式
#   s'' = s sin²α φ'^2 - g cosα,  (s² φ')' = 0
# を数値積分し，最高点の高さ・高さの振動の周期・1 周の時間を測る
import numpy as np
from scipy.integrate import solve_ivp
def integrate(al, g, h0, v0, vs=0.0, tmax=None, stop=True):
    s0 = h0/np.cos(al); r0 = s0*np.sin(al)
    Lz = r0*v0                                   # r v_φ（単位質量）
    def f(t, y):
        s, sd, ph = y; r = s*np.sin(al)
        return [sd, s*np.sin(al)**2*(Lz/r**2)**2 - g*np.cos(al), Lz/r**2]
    top = lambda t, y: y[1]; top.direction = -1
    turn = lambda t, y: y[2] - 2*np.pi; turn.terminal = stop
    T0 = 2*np.pi*r0/v0
    sol = solve_ivp(f, [0, tmax or 50*T0], [s0, vs, 0.0], events=[top, turn], rtol=1e-11, atol=1e-13, dense_output=True)
    return sol
def hmax(s):
    sol = integrate(s['α'], s['g'], s['h_0'], 2*np.sqrt(s['g']*s['h_0']))
    return sol.y_events[0][0][0]*np.cos(s['α'])
def Tr(s):
    al, g, h0 = s['α'], s['g'], s['h_0']
    vc = np.sqrt(g*h0)                           # 円運動の速さは数値でも確かめる
    sol = integrate(al, g, h0, vc, vs=1e-5*np.sqrt(g*h0), stop=False)
    t = sol.t_events[0]
    return t[1] - t[0]
def Tc(s):
    al, g, h0 = s['α'], s['g'], s['h_0']
    sol = integrate(al, g, h0, np.sqrt(g*h0))
    assert abs(sol.y[1]).max() < 1e-8*np.sqrt(g*h0)   # 高さが変わらない＝等速円運動
    return sol.t_events[1][0]
def vphi(s):
    al, g, h0, v0, h = s['α'], s['g'], s['h_0'], s['v_0'], s['h']
    sol = integrate(al, g, h0, v0)                # 最高点までに高さ h を通る時刻の v_φ
    ts = np.linspace(0, sol.t_events[0][0], 20001); ss = sol.sol(ts)[0]*np.cos(al)
    i = np.argmin(abs(ss - h)); assert abs(ss[i] - h) < 1e-3*h
    t = ts[i]
    from scipy.optimize import brentq
    t = brentq(lambda tt: sol.sol(tt)[0]*np.cos(al) - h, ts[max(i-1,0)], ts[min(i+1, len(ts)-1)])
    r = sol.sol(t)[0]*np.sin(al); dph = (sol.sol(t + 1e-6)[2] - sol.sol(t - 1e-6)[2])/2e-6
    return r*dph
sets = [{'α': 0.5, 'g': 9.8, 'h_0': 0.3, 'v_0': 2.4, 'h': 0.42}, {'α': 1.1, 'g': 9.8, 'h_0': 1.2, 'v_0': 5.0, 'h': 1.5}]
for s in sets: print(hmax(s), Tr(s), Tc(s), vphi(s))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'v_c', lambda s: 2*np.pi*s['h_0']*np.tan(s['α'])/Tc(s)), ('1', 'T_c', Tc),
  ('2', 'v_φ', vphi), ('3', 'h_max', hmax), ('4', 'T_r', Tr),
  ('5', 'T_r/T_c', lambda s: Tr(s)/Tc(s)),
  ('5', 'sinα', np.sin(__import__('scipy.optimize', fromlist=['brentq']).brentq(lambda a: Tr({'α': a, 'g': 9.8, 'h_0': 1.0})/Tc({'α': a, 'g': 9.8, 'h_0': 1.0}) - 1, 0.3, 1.2, xtol=1e-10))),
], vals=sets, tol=3e-5)

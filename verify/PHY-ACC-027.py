# 直列 RLC：微分方程式を数値積分して，(i) 位相差の測定から Q,R，(ii) 自由減衰の時定数，(iii) うなりの包絡線の遅れを直接測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def phase_lag(R, L, C, w):
    f = lambda t, y: [y[1], (np.sin(w*t) - R*y[1] - y[0]/C)/L]
    t0 = 40*2*L/R; T = 2*np.pi/w
    s = solve_ivp(f, (0, t0 + T), [0, 0], rtol=1e-10, atol=1e-13, dense_output=True, method='DOP853')
    t = np.linspace(t0, t0 + T, 4000, endpoint=False); i = s.sol(t)[1]
    a = 2*np.mean(i*np.sin(w*t)); b = 2*np.mean(i*np.cos(w*t))   # i = A sin(wt - φ)
    return -np.arctan2(b, a)

# 規格化した回路 (ω0=1) で Q を決め，測定値 φ=0.20 at Δf/f0=0.002 を再現する Q を数値で探す
Qf = brentq(lambda Q: phase_lag(1/Q, 1.0, 1.0, 1.002) - 0.20, 10, 200, xtol=1e-6)
print('Q =', Qf)
Lr = 10e-3; w0 = 2*np.pi*20.00e3
Rr = w0*Lr/Qf; tau_num = 2*Lr/Rr
# 自由減衰：初期電荷を与えて電流の包絡線の減り方を測る（規格化回路 Q=50）
Q = 50.0; R = 1/Q
f = lambda t, y: [y[1], (-R*y[1] - y[0])]
s = solve_ivp(f, (0, 300), [1.0, 0.0], rtol=1e-11, atol=1e-13, dense_output=True, method='DOP853')
tt = np.linspace(0, 300, 300001); ii = s.sol(tt)[1]
pk = [k for k in range(1, len(tt) - 1) if ii[k] > ii[k-1] and ii[k] > ii[k+1]]
slope = np.polyfit(tt[pk], np.log(ii[pk]), 1)[0]
assert abs(-1/slope - 2*Q/1.0) < 0.05*2*Q      # τ = 2Q/ω0（規格化）
# うなり：ω0±δ を重ねた電源
d = 0.002
g = lambda t, y: [y[1], (np.sin((1 + d)*t) + np.sin((1 - d)*t) - R*y[1] - y[0])]
s = solve_ivp(g, (0, 5000), [0, 0], rtol=1e-10, atol=1e-12, dense_output=True, method='DOP853', max_step=0.5)
tq = np.arange(1500, 4600, 0.01); iq = s.sol(tq)[1]
P = 2*np.pi; n = int(round(P/0.01))
dem = np.convolve(iq*np.sin(tq), np.ones(n)/n, mode='same')   # 包絡線 ∝ cos(δ(t-Δt))
# 電源の包絡線 cos δt の 0 点 t = (k+1/2)π/δ の近くで dem の 0 点を探す
k = int(np.ceil(2000*d/np.pi - 0.5)); tz = (k + 0.5)*np.pi/d
j = np.where((tq > tz - 50) & (tq < tz + 400))[0]
z = j[np.where(np.sign(dem[j][:-1]) != np.sign(dem[j][1:]))[0][0]]
dt_env = tq[z] - tz
print('包絡線の遅れ', dt_env, ' 2Q/ω0 =', 2*Q)
assert abs(dt_env - 2*Q) < 3

Qs, w, ws, dw = sp.symbols('Q ω ω_0 Δω', positive=True)
check(__file__, [('1', 'tanφ', Qs*(w/ws - ws/w)), ('2', 'φ', 2*Qs*(w - ws)/ws), ('3', 'Q', Qf), ('3', 'R', Rr),
                 ('4', 'τ', 2*Qs/ws), ('4', 'τの値', tau_num), ('5', 'Δt', 2*Qs/ws)],
      vals=[{Qs: 3.1, w: 1.3, ws: 0.9, dw: 0.02}, {Qs: 17, w: 0.7, ws: 1.6, dw: 0.005}], tol=1.5e-2)

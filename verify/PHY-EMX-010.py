# 交流電場の倒立振り子：もとの運動方程式（ラグランジアンから導く）を数値積分し，ゆっくりした振動の角振動数・安定の境目・速いゆれの振幅を直接測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

t, m, g, A, l, W = sp.symbols('t m g A l Ω', positive=True)
th = sp.Function('θ')(t)
# 鉛直上向きの位置 y = l cosθ，ポテンシャル m(g - A cosΩt) y（電場の力 mA cosΩt 上向き）
Lag = sp.Rational(1, 2)*m*l**2*th.diff(t)**2 - m*(g - A*sp.cos(W*t))*l*sp.cos(th)
eom = sp.solve(sp.diff(Lag.diff(th.diff(t)), t) - Lag.diff(th), th.diff(t, 2))[0]
TH = sp.Symbol('θ'); eom1 = eom.subs(th, TH)

def full(Av, lv, gv, Wv, th0, tend):
    f = lambda tt, y: [y[1], (gv - Av*np.cos(Wv*tt))*np.sin(y[0])/lv]
    return solve_ivp(f, (0, tend), [th0, 0.0], rtol=1e-10, atol=1e-12, dense_output=True, max_step=2*np.pi/Wv/40)
def slow_freq(Av, lv, gv, Wv, th0=0.03):
    ws_est = np.sqrt(max(Av**2/(2*lv**2*Wv**2) - gv/lv, 1e-6))
    tend = 8*2*np.pi/ws_est; s = full(Av, lv, gv, Wv, th0, tend)
    T = 2*np.pi/Wv; tt = np.arange(0, tend, T/64); y = s.sol(tt)[0]
    k = 64; ys = np.convolve(y, np.ones(k)/k, mode='valid'); ts = tt[k//2:k//2 + len(ys)]
    z = ts[1:][np.sign(ys[1:]) != np.sign(ys[:-1])]
    return np.pi/np.mean(np.diff(z)), s
def unstable(Av, lv, gv, Wv):
    s = full(Av, lv, gv, Wv, 0.01, 60.0)
    return np.abs(s.sol(np.linspace(0, 60, 6000))[0]).max() > 0.5

Av, lv, gv, Wv = 2.0e-8*1.4e6/1.0e-4, 0.40, 9.8, 80.0
ws_num, s = slow_freq(Av, lv, gv, Wv)
print('ω_s 数値', ws_num)
# 安定の境目
Wc_num = brentq(lambda Wx: 0.5 - unstable(Av, lv, gv, Wx), 60, 140, xtol=0.2)
print('Ω_c 数値', Wc_num)
# 速いゆれの振幅：ゆっくりした部分を移動平均で除いた残り（Θ が小さいとき ξ0 ≈ A Θ/(l Ω^2)）
T = 2*np.pi/Wv; tt = np.arange(0, 3, T/64); y = s.sol(tt)[0]
ys = np.convolve(y, np.ones(64)/64, mode='same'); xi = (y - ys)[200:-200]; Th = ys[200:-200]
ratio = np.max(np.abs(xi))/np.max(np.abs(Th))
assert abs(ratio - Av/(lv*Wv**2))/(Av/(lv*Wv**2)) < 0.1

Th_, tt_ = sp.symbols('Θ t')
xi_s = A*sp.sin(Th_)*sp.cos(W*tt_)/(l*W**2)
assert sp.simplify(sp.diff(xi_s, tt_, 2) + A/l*sp.sin(Th_)*sp.cos(W*tt_)) == 0
avg = sp.simplify(W/(2*sp.pi)*sp.integrate((eom1.subs(t, tt_).subs(TH, Th_ + sp.Symbol('x'))).diff(sp.Symbol('x')).subs(sp.Symbol('x'), 0)*xi_s, (tt_, 0, 2*sp.pi/W)))
Thdd = sp.simplify(g/l*sp.sin(Th_) + avg)
Ueff = m*g*l*sp.cos(Th_) + m*A**2*sp.sin(Th_)**2/(4*W**2)
assert sp.simplify(-sp.diff(Ueff, Th_)/(m*l**2) - Thdd) == 0
KEavg = sp.simplify(W/(2*sp.pi)*sp.integrate(sp.Rational(1, 2)*m*l**2*sp.diff(xi_s, tt_)**2, (tt_, 0, 2*sp.pi/W)))
assert sp.simplify(KEavg - m*A**2*sp.sin(Th_)**2/(4*W**2)) == 0
Wc = A/sp.sqrt(2*g*l)
ws = sp.sqrt(sp.solve(sp.Eq(sp.Symbol('w')**2, -sp.diff(Thdd, Th_).subs(Th_, 0)), sp.Symbol('w'))[0]**2)
vals = [{A: 30.0, l: 0.5, g: 9.8, W: 9.0, m: 0.7, TH: 0.3, Th_: 0.3, tt_: 0.4}, {A: 50.0, l: 1.2, g: 3.0, W: 10.0, m: 1.9, TH: 1.1, Th_: 1.1, tt_: 1.3}]
check(__file__, [('1', 'θの角加速度', eom1.subs(t, tt_)), ('2', 'ξ', xi_s), ('3', 'Θの角加速度', Thdd), ('3', 'Ω_c', Wc), ('3', 'ω_s', ws),
                 ('4', 'Ω_c', Wc_num), ('4', 'ω_s', ws_num), ('5', 'U_eff', Ueff)], vals=vals, tol=3e-2)

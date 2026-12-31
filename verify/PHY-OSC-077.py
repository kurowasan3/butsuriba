# PHY-OSC-077 : 跳ねる動物の脚をばねとみなす（数値積分で接地時間・最大の縮みを出し，相似則は記号計算で）
import sympy as sp, numpy as np, sys, pathlib
from scipy.integrate import solve_ivp
m, g, k, H, S, sig, lam, E, l = sp.symbols('m g k H S sigma lambda E l', positive=True)
s0 = m*g/k
# (2) エネルギー保存を x について解く
x = sp.symbols('x', positive=True)
xm = [r for r in sp.solve(sp.Eq(m*g*(H + x), k*x**2/2), x) if r.subs({m: 1, g: 1, k: 1, H: 1}) > 0][0]
# 数値積分：落下→接地→離地
def run(mv, kv, gv, Hv):
    def f(t, y):   # y = (高さ z（ばね下端の地面からの高さ）, 速度)
        z, v = y
        F = -mv*gv + (kv*(-z) if z < 0 else 0.0)
        return [v, F/mv]
    ev1 = lambda t, y: y[0]; ev1.direction = -1
    ev2 = lambda t, y: y[0]; ev2.direction = 1
    r = solve_ivp(f, [0, 50], [Hv, 0], events=[ev1, ev2], rtol=1e-11, atol=1e-13, max_step=1e-3, dense_output=True)
    t_in = r.t_events[0][0]; t_out = [t for t in r.t_events[1] if t > t_in][0]
    ts = np.linspace(t_in, t_out, 20001)
    zmin = r.sol(ts)[0].min()
    return t_out - t_in, -zmin
mv, kv, gv = 2.0, 300.0, 9.8
s0v = mv*gv/kv
tc, xmn = run(mv, kv, gv, 1.5*s0v)
assert abs(tc - 4*np.pi/3*np.sqrt(mv/kv)) < 1e-5, tc
assert abs(xmn - 3*s0v) < 1e-6
tc2, xm2 = run(mv, kv, gv, 0.37)
assert abs(xm2 - float(xm.subs({m: mv, g: gv, k: kv, H: 0.37}))) < 1e-6
# (4) 最大の縮みが sigma S/k となる H
Hmax = sp.solve(sp.Eq(xm, sig*S/k), H)[0]
# (5) 相似：m→λ^3 m, S→λ^2 S, l→λ l, k=ES/l
k1 = E*S/l
Hl = Hmax.subs({k: E*lam**2*S/(lam*l), m: lam**3*m, S: lam**2*S}, simultaneous=True)
Hl = sp.simplify(Hl.subs(sig, 6*m*g/S).subs(E, k*l/S))
H5 = sp.simplify(Hl / s0)
print('H5/s0 =', H5)
assert sp.simplify(H5 - (18 - 6*lam)) == 0
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
s0s = sp.Symbol('s_0')
vals = [{m: 1.3, g: 9.8, k: 210.0, H: 0.21, S: 0.7, sig: 50.0, lam: 1.7, s0s: 0.06},
        {m: 0.4, g: 9.8, k: 35.0, H: 0.05, S: 2.1, sig: 9.0, lam: 0.6, s0s: 0.11}]
T0 = 2*sp.pi*sp.sqrt(m/k)
check(__file__, [('1', 's_0', s0), ('1', 'T_0', T0),
                 ('2', 'x_m', sp.simplify(xm.subs(g, s0s*k/m))),
                 ('3', 't_c', 4*sp.pi/3*sp.sqrt(m/k)), ('4', 'H_max', Hmax), ('5', 'H_max', H5*s0s)],
      vals=vals)

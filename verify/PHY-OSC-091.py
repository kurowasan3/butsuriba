# PHY-OSC-091 : 板と小物体（別々のばね）。付着・すべりを判定しながら数値積分して確かめる
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
m, k, al, x, mu, g, c = sp.symbols('m k alpha x mu g c', positive=True)
# (1)(2) 記号で
a = -(k + al*k)*x/(3*m); f = sp.simplify(m*a + al*k*x)
w = sp.sqrt((1 + al)*k/(3*m))
Ac = sp.solve(sp.Eq(f.subs(x, sp.Symbol('A')), mu*m*g), sp.Symbol('A'))[0]
Ac_c = sp.simplify(Ac.subs(mu, c*k/(m*g)))
# (3)(4) 数値：α=2、x=3c から放す
mv, kv, gv, muv = 0.4, 20.0, 9.8, 0.3
cv = muv*mv*gv/kv
def rhs(t, s):
    xp, xq, vp, vq = s
    rel = vq - vp
    fr = -np.sign(rel)*muv*mv*gv   # Q にはたらく動摩擦
    return [vp, vq, (-kv*xp - fr)/(2*mv), (-2*kv*xq + fr)/mv]
# 直後の加速度
d0 = rhs(0, [3*cv, 3*cv, 0, -1e-12])
assert abs(d0[2] + 2*muv*gv) < 1e-9 and abs(d0[3] + 5*muv*gv) < 1e-9
ev = lambda t, s: s[3] - s[2]; ev.terminal = True; ev.direction = 1
r = solve_ivp(rhs, [1e-9, 10], [3*cv, 3*cv, -2*muv*gv*1e-9, -5*muv*gv*1e-9], events=ev, rtol=1e-12, atol=1e-14, dense_output=True, max_step=1e-3)
t1 = r.t_events[0][0]; xp, xq, vp, vq = r.y_events[0][0]
wP = np.sqrt(kv/(2*mv))
print(np.cos(wP*t1), (xp - xq)/cv)
assert abs(np.cos(wP*t1) - 0.4) < 1e-6 and abs((xp - xq)/cv - 1.8) < 1e-6
E0 = 0.5*kv*(3*cv)**2 + 0.5*2*kv*(3*cv)**2
E1 = 0.5*2*mv*vp**2 + 0.5*mv*vq**2 + 0.5*kv*xp**2 + 0.5*2*kv*xq**2
assert abs((E0 - E1) - 1.8*kv*cv**2) < 1e-9
# (5) α=1/2：大きな振幅でも摩擦 0
assert sp.simplify(f.subs(al, sp.Rational(1, 2))) == 0
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 0.4, k: 20.0, al: 1.7, x: 0.03, mu: 0.3, g: 9.8, c: 0.05}, {m: 1.3, k: 7.0, al: 0.9, x: -0.2, mu: 0.6, g: 9.8, c: 0.3}]
check(__file__, [('1', 'ω', w), ('1', 'f', f), ('2', 'A_c', Ac_c), ('3', 'a_P', -2*mu*g), ('3', 'a_Q', -5*mu*g),
                 ('4', 'cos(ω_P t_1)', np.cos(wP*t1)), ('4', 'ℓ', lambda s: s[c]*(xp - xq)/cv),
                 ('4', 'Q_h', lambda s: s[k]*s[c]**2*(E0 - E1)/(kv*cv**2)), ('5', 'α', sp.Rational(1, 2))], vals=vals, tol=1e-6)

# PHY-GRV-039：重力波による連星の軌道の縮み
# 円運動の式を SymPy で解いて E(d),T(d) を出し，dd/dt は dE/dt=-L から，dT/dt は合成関数の微分で，合体時間は ODE の数値積分で求める
import sys, pathlib, math
import sympy as sp
from scipy.integrate import solve_ivp
G, m, d, c, v = sp.symbols('G m d c v', positive=True)
vs = sp.solve(sp.Eq(m*v**2/(d/2), G*m**2/d**2), v)[0]
T = 2*sp.pi*(d/2)/vs
E = 2*m*vs**2/2 - G*m**2/d
L = sp.Rational(64, 5)*G**4*m**5/(c**5*d**5)
dd = -L/sp.diff(E, d)
dT = sp.diff(T, d)*dd
def tc_num(Gv, mv, cv, d0):
    K = float(dd.subs({G: Gv, m: mv, c: cv, d: 1}))      # dd/dt = K/d^3
    ev = lambda t, y: y[0] - 1e-3*d0; ev.terminal = True
    s = solve_ivp(lambda t, y: [K/y[0]**3], (0, 1e9), [d0], events=ev, rtol=1e-12, atol=1e-15)
    t1 = s.t_events[0][0]
    return t1 + (1e-3*d0)**4/(4*abs(K))                    # 最後の 0.1% の距離は解析的に足す（寄与 1e-12）
f = lambda e: (lambda s: float(e.subs({G: s['G'], m: s['m'], d: s['d'], c: s['c']})))
beta = None
s0 = dict(G=1.3, m=0.8, c=2.0, d=1.1)
tc0 = tc_num(s0['G'], s0['m'], s0['c'], s0['d'])
beta = tc0*abs(f(dT)(s0))/f(T)(s0)
t5 = float(f'{beta*3.2e4/2.0e-12:.2g}')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [dict(G=1.3, m=0.8, c=2.0, d=1.1, d_0=1.1), dict(G=0.5, m=2.0, c=3.5, d=0.6, d_0=0.9)]
check(__file__, [('1', 'T', f(T)), ('1', 'E', f(E)), ('2', 'dd/dt', f(dd)), ('3', 'dT/dt', f(dT)),
                 ('4', 't_c', lambda s: tc_num(s['G'], s['m'], s['c'], s['d_0'])), ('4', 'β', beta), ('5', 't_c', t5)], vals=vals, tol=1e-6)

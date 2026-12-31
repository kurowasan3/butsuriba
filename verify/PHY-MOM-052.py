# 新作（2026-12-31）：ちょうつがいでつないだ3球の両端に同じ向きの速度（衝突時の相対速さ・張力）
# (Y, θ) を一般化座標にしたラグランジュの方程式を数値積分して確かめる
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
t = sp.symbols('t'); Y = sp.Function('Y')(t); th = sp.Function('th')(t)
m_, M_, l_, v_ = sp.symbols('m M l v', positive=True)
xA, yA = l_*sp.sin(th), Y + l_*sp.cos(th)
K = sp.Rational(1, 2)*M_*Y.diff(t)**2 + 2*sp.Rational(1, 2)*m_*(xA.diff(t)**2 + yA.diff(t)**2)
eqs = [sp.diff(K.diff(q.diff(t)), t) - K.diff(q) for q in (Y, th)]
a1, a2 = sp.symbols('a1 a2'); d1, d2, q2 = sp.symbols('d1 d2 q2')
rep = {Y.diff(t, 2): a1, th.diff(t, 2): a2}
eqs = [e.subs(rep) for e in eqs]
sol = sp.solve(eqs, [a1, a2])
rep2 = {Y.diff(t): d1, th.diff(t): d2, th: q2}
f1 = sp.lambdify((q2, d1, d2, m_, M_, l_), sol[a1].subs(rep2)); f2 = sp.lambdify((q2, d1, d2, m_, M_, l_), sol[a2].subs(rep2))
def run(m, M, l, v):
    def f(tt, y): return [y[2], y[3], f1(y[1], y[2], y[3], m, M, l), f2(y[1], y[2], y[3], m, M, l)]
    ev = lambda tt, y: y[1] - 1e-7; ev.terminal = True
    s = solve_ivp(f, [0, 100], [0, np.pi/2, 0, -v/l], events=ev, rtol=1e-11, atol=1e-13)
    y = s.y[:, -1]
    def tension(y):
        q, dY, dq = y[1], y[2], y[3]
        aY, aq = f1(q, dY, dq, m, M, l), f2(q, dY, dq, m, M, l)
        ax = l*(np.cos(q)*aq - np.sin(q)*dq**2); ay = aY - l*(np.sin(q)*aq + np.cos(q)*dq**2)
        return -m*(ax*np.sin(q) + ay*np.cos(q))
    w = 2*abs(l*np.cos(y[1])*y[3])
    return dict(VG=2*m*v/(2*m+M), T0=tension([0, np.pi/2, 0, -v/l]), w=w, VB=y[2], T1=tension(y))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cases = [(1.0, 2.5, 0.8, 1.3), (0.4, 0.3, 1.7, 2.0)]
R = [run(*c) for c in cases]
vals = [{'m': c[0], 'M': c[1], 'l': c[2], 'v': c[3]} for c in cases]
pick = lambda key: (lambda V: [r for r, c in zip(R, cases) if abs(c[0]-V['m']) < 1e-12][0][key])
check(__file__, [('1', 'V_G', pick('VG')), ('2', 'T_0', pick('T0')), ('3', 'w', pick('w')), ('3', 'V_B', pick('VB')),
  ('4', 'T_1', pick('T1')), ('4', 'T_1/T_0', lambda V: pick('T1')(V)/pick('T0')(V)),
  ('5', 'M→∞ での w', lambda V: 2*V['v']), ('5', 'M→∞ での T_1', lambda V: V['m']*V['v']**2/V['l']),
  ('5', 'M→0 での w', 0), ('5', 'M→0 での T_1', 0)], vals=vals, tol=1e-5)
# 極限の数値確認
rb = run(1.0, 1e6, 0.8, 1.3); assert abs(rb['w']-2.6) < 1e-4 and abs(rb['T1']-1.3**2/0.8) < 1e-4
rs = run(1.0, 1e-4, 0.8, 1.3); assert rs['w'] < 0.03

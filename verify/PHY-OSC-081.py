# PHY-OSC-081 : 糸に付けた3個の小球の横振動（行列の固有値と，非線形の数値積分で確認）
import sympy as sp, numpy as np, sys, pathlib
from scipy.integrate import solve_ivp
T, m, a, d, t, w = sp.symbols('T m a d t w', positive=True)
K = sp.Matrix([[2, -1, 0], [-1, 2, -1], [0, -1, 2]])*T/(m*a)
ev = K.eigenvects()
modes = {}
for val, mult, vecs in ev:
    vv = vecs[0]
    modes[sp.nsimplify(val*m*a/T)] = vv
print(modes)
w1 = sp.sqrt((2 - sp.sqrt(2))*T/(m*a)); w2 = sp.sqrt(2*T/(m*a)); w3 = sp.sqrt((2 + sp.sqrt(2))*T/(m*a))
vals_set = sorted([sp.sqrt(e*T/(m*a)) for e in modes], key=lambda z: float(z.subs({T: 1, m: 1, a: 1})))
assert all(sp.simplify(x - y) == 0 for x, y in zip(vals_set, [w1, w2, w3]))
v1 = modes[2 - sp.sqrt(2)]; v3 = modes[2 + sp.sqrt(2)]; v2 = modes[2]
r1 = sp.simplify(v1[1]/v1[0]); r3 = sp.simplify(v3[1]/v3[0])
assert v2[1] == 0 and sp.simplify(v2[0] + v2[2]) == 0
# (4) 行列の指数関数で解く
y0 = sp.Matrix([0, d, 0])
P, D = K.diagonalize()
cosM = P*sp.diag(*[sp.cos(sp.sqrt(D[i, i])*t) for i in range(3)])*P.inv()
y = sp.simplify(cosM*y0)
# 数値：本物の幾何（糸の長さが変わり張力も変わる）を張力一定・小振幅で積分
Tv, mv, av, dv = 3.0, 0.2, 0.5, 1e-4
def f(tt, s):
    ys = np.concatenate([[0], s[:3], [0]])
    F = [Tv*((ys[i+2]-ys[i+1])/np.hypot(av, ys[i+2]-ys[i+1]) + (ys[i]-ys[i+1])/np.hypot(av, ys[i]-ys[i+1])) for i in range(3)]
    return np.concatenate([s[3:], np.array(F)/mv])
tt = np.linspace(0, 3, 7)
sol = solve_ivp(f, [0, 3], [0, dv, 0, 0, 0, 0], t_eval=tt, rtol=1e-11, atol=1e-16)
yy = sp.lambdify(t, y.subs({T: Tv, m: mv, a: av, d: dv}), 'numpy')
for i, ti in enumerate(tt):
    assert np.allclose(sol.y[:3, i], np.array(yy(ti), dtype=float).ravel(), atol=1e-9)
w1s, w3s = sp.symbols('omega_1 omega_3', positive=True)
yA = sp.simplify(y[0].subs({w1: w1s}))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{T: 2.0, m: 0.3, a: 0.4, d: 0.01, t: 0.37, w: 0.02, w1s: 1.7, w3s: 4.4},
        {T: 5.0, m: 0.1, a: 1.1, d: 0.03, t: 1.9, w: -0.01, w1s: 0.6, w3s: 2.3}]
yA_s = d*(sp.cos(w1s*t) - sp.cos(w3s*t))/(2*sp.sqrt(2)); yB_s = d*(sp.cos(w1s*t) + sp.cos(w3s*t))/2
# 記号の形を (4) の y と照合
sub = {w1s: w1, w3s: w3}
assert all(abs(float((yA_s.subs(sub) - y[0]).subs({T: 2, m: 0.3, a: 0.4, d: 0.01, t: tv}))) < 1e-12 for tv in [0.3, 1.1, 2.7])
assert all(abs(float((yB_s.subs(sub) - y[1]).subs({T: 2, m: 0.3, a: 0.4, d: 0.01, t: tv}))) < 1e-12 for tv in [0.3, 1.1, 2.7])
check(__file__, [('1', 'F_y', -2*T*w/a), ('2', 'ω_2', w2), ('3', 'r_1', r1), ('3', 'ω_1', w1), ('3', 'r_3', r3), ('3', 'ω_3', w3),
                 ('4', 'y_A', yA_s), ('4', 'y_B', yB_s), ('5', 'ω_3/ω_1', sp.simplify(w3/w1))], vals=vals)

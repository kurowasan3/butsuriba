# レーザー冷却：吸収（正面から）と等方的な放出を乱数で何度もくり返し，止まるまでの回数・距離・エネルギーの出入りを数える
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
rng = np.random.default_rng(7)
M, v0, lam, h, t0 = 1.4e-25, 3.0e2, 7.8e-7, 6.6e-34, 2.0e-8
p = h/lam
vel = np.array([v0, 0, 0]); x = 0.0; n = 0; Ein = Eout = 0.0; c = 3.0e8; nu0 = c/lam
KE0 = 0.5*M*v0**2
while vel[0] > 0:
    # 吸収：振動数はその時の速さに合わせる（(5)(i) のように振動数を変えていく）
    nu = nu0/(1 + vel[0]/c); Ein += h*nu
    vel = vel + np.array([-h*nu/c, 0, 0])/M
    u = rng.normal(size=3); u /= np.linalg.norm(u)           # 等方的な放出
    # 放出：原子の立場で振動数 ν0 → 実験室では ν0(1 + v·u/c)（1次）
    Eout += h*nu0*(1 + vel @ u/c)
    vel = vel - (h*nu0/c)*u/M
    x += vel[0]*t0; n += 1
print('回数', n, ' 距離', x, ' 光が持ち去った正味', Eout - Ein, ' 運動エネルギーの減少', KE0 - 0.5*M*vel@vel)
N_th = M*v0*lam/h
assert abs(n/N_th - 1) < 0.02
assert abs(x/0.15 - 1) < 0.03
assert abs((Eout - Ein)/(KE0 - 0.5*M*vel@vel) - 1) < 0.05
# (1)(2) 保存則を正確に解く
Ms, vs, cs, hs, nus, nu0s = sp.symbols('M v c h ν ν_0', positive=True)
vp = sp.symbols("v'")
s1 = sp.solve(sp.Eq(Ms*vs - hs*nus/cs, Ms*vp), vp)[0]
dv = sp.simplify(vs - s1)
# エネルギー保存で (Δv)^2 を落とす：KE の差を Δv の1次で
d = sp.symbols('d')
ke = sp.expand(sp.Rational(1, 2)*Ms*(vs**2 - (vs - d)**2))
ke1 = ke.coeff(d, 1)*d
nu_sol = sp.solve(sp.Eq(hs*nu0s, hs*nus + ke1.subs(d, dv)), nus)[0]
change = sp.simplify(nu0s - nu_sol)
lam_s = sp.symbols('λ', positive=True)
vals = [{Ms: 1.3, vs: 0.4, cs: 2.9, hs: 0.7, nus: 1.6, nu0s: 1.9}, {Ms: 0.6, vs: 0.9, cs: 5.1, hs: 1.2, nus: 0.8, nu0s: 2.4}]
check(__file__, [('1', 'Δv', dv), ('2', 'ν', nu_sol), ('3', 'N', vs/dv), ('3', 'Nの値', N_th),
                 ('4', 'a', (h/(M*lam))/t0), ('4', '距離', v0**2/(2*(h/(M*lam))/t0)), ('5', '(i) 変化量', change)], vals=vals, tol=1.5e-2)

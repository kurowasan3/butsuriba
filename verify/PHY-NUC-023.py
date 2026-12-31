# 降着円盤とエディントン光度：弱い抵抗を受けて渦巻き状に落ちるガスの小片の運動を数値積分し，抵抗で失われたエネルギー（＝光）を直接求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

GM, m, r0, R = 2.3, 0.7, 15.0, 1.0
k = 2e-5                                                   # 速度に比例する弱い抵抗（円盤の粘性のかわり）
def rhs(t, y):
    x, yy, vx, vy, W = y
    r = np.hypot(x, yy)
    ax = -GM*x/r**3 - k*vx; ay = -GM*yy/r**3 - k*vy
    return [vx, vy, ax, ay, k*m*(vx*vx + vy*vy)]          # W：抵抗で失われた仕事（光になる）
hit = lambda t, y: np.hypot(y[0], y[1]) - R; hit.terminal = True
s = solve_ivp(rhs, (0, 1e8), [r0, 0, 0, np.sqrt(GM/r0), 0], events=hit, rtol=1e-10, atol=1e-12, max_step=20)
y = s.y[:, -1]
v2 = y[2]**2 + y[3]**2
E1 = 0.5*m*v2 - GM*m/R; E0 = 0.5*m*GM/r0 - GM*m/r0
print('円盤で失われた', y[4], ' 力学的エネルギーの差', E0 - E1, ' 表面での運動エネルギー', 0.5*m*v2, ' GMm/2R', GM*m/(2*R))
assert abs(y[4] - (E0 - E1)) < 1e-6
assert abs(0.5*m*v2 - GM*m/(2*R)) < 1.5e-2*GM*m/R         # ゆっくり落ちれば表面でも円軌道の速さ
disk = GM*m/(2*R) - GM*m/(2*r0)                            # r0 → ∞ で GMm/(2R)
total = disk + 0.5*m*GM/R
assert abs(total - (GM*m/R - GM*m/(2*r0))) < 1e-12
# (3) 数値
eta = 2.1/10; ratio = eta/0.0070
# (4) 光の力と引力の比を色々な r で
Gs, Ms, mp, cs, sig, Lsym, Rs, mu = sp.symbols('G M m_p c σ L R μ', positive=True)
r = sp.symbols('r', positive=True)
Frad = Lsym/(4*sp.pi*r**2)*sig/cs
Fg = Gs*Ms*mp/r**2
LE = sp.solve(sp.Eq(Frad, Fg), Lsym)[0]
assert sp.simplify(sp.diff(LE, r)) == 0                    # r によらない
mumax = sp.solve(sp.Eq(Gs*Ms*mu/Rs, LE), mu)[0]
assert sp.diff(mumax, Ms) == 0                             # M によらない
LE_He = sp.solve(sp.Eq(2*Frad, Gs*Ms*4*mp/r**2), Lsym)[0]
mm = sp.symbols('m', positive=True); rr = sp.symbols('r', positive=True)
v_c = sp.sqrt(Gs*Ms/rr)
Emech = sp.Rational(1, 2)*mm*v_c**2 - Gs*Ms*mm/rr
vals = [{Gs: 1.3, Ms: 2.1, mp: 0.4, cs: 3.3, sig: 0.6, Rs: 0.9, mu: 0.25, mm: 0.8, rr: 1.7},
        {Gs: 0.6, Ms: 0.9, mp: 1.7, cs: 2.2, sig: 1.4, Rs: 2.5, mu: 1.1, mm: 0.3, rr: 0.6}]
check(__file__, [('1', 'E', Emech), ('2', 'L_d', Gs*Ms*mu/(2*Rs)), ('2', 'L', Gs*Ms*mu/Rs),
                 ('3', 'η', (Gs*Ms*mu/Rs)/(mu*cs**2)), ('3', 'ηの値', eta), ('3', '倍', ratio),
                 ('4', 'L_E', LE), ('5', '(i) μ_max', mumax), ('5', '(iii) 倍', LE_He/LE)], vals=vals)

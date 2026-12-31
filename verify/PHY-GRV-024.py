# PHY-GRV-024：楕円→円軌道への移行と，静止させた探査機の落下時間
# (1)-(3) は保存則を SymPy で連立して解き，(4)(5) は落下の運動方程式 dr/dt=-sqrt(2GM(1/r-1/r0)) を数値積分して出す（細い楕円の面積は使わない）
import sys, pathlib, math
import sympy as sp
from scipy.integrate import quad
G, M, R = sp.symbols('G M R', positive=True)
vp, va = sp.symbols('v_p v_a', positive=True)
sol = sp.solve([sp.Eq(2*R*vp, 6*R*va), sp.Eq(vp**2/2 - G*M/(2*R), va**2/2 - G*M/(6*R))], [vp, va], dict=True)[0]
V = sp.sqrt(G*M/(2*R))
vL = sp.sqrt(2*(G*M/R - G*M/(2*R)))
def fall_time(r0, r1, GM):   # r0 で静止 → r1 までの時間。r = r0 sin^2(u) と置いて特異点を消す
    f = lambda u: 2*r0*math.sin(u)*math.cos(u) / math.sqrt(2*GM*(1/(r0*math.sin(u)**2) - 1/r0))
    return quad(f, math.asin(math.sqrt(r1/r0)), math.pi/2, epsabs=0, epsrel=1e-12)[0]
t4 = lambda s: fall_time(2*s['R'], s['R'], s['G']*s['M'])
# (5) r0 から中心まで（r1→0）と円軌道の周期の比
r0, GM = 3.7, 2.2
ratio = fall_time(r0, 1e-14, GM) / (2*math.pi*math.sqrt(r0**3/GM))
days = float(f'{365*ratio:.2g}')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{G: 1.3, M: 2.1, R: 0.7}, {G: 0.6, M: 5.0, R: 1.9}]
check(__file__, [('1', 'v_P', sol[vp]), ('1', 'v_A', sol[va]), ('2', 'Δv_1', sol[vp] - V),
                 ('3', 'Δv_2', V), ('3', 'v_L', vL),
                 ('4', 't', lambda s: t4({'G': s[G], 'M': s[M], 'R': s[R]})),
                 ('5', 't_0/T_0', ratio), ('5', '日数', days)], vals=vals, tol=1e-6)

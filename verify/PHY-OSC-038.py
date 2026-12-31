# 箱の中のばね・P・Q：P、Q の運動を数値積分し（床は硬いばね＋ダンパーでモデル化）、はかりの読み N = 箱が受ける力から計算して照合
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M, m, k, g, h, t = sp.symbols('M m k g h t', positive=True)
w = sp.sqrt(k / m)
# P の運動：sympy で解く（伸び s、はじめ 2mg/k で静止）
s = sp.Function('s')
ss = sp.dsolve(sp.Eq(m * s(t).diff(t, 2), -(k * s(t) - m * g)), s(t), ics={s(0): 2 * m * g / k, s(t).diff(t).subs(t, 0): 0}).rhs
Nfall = M * g + k * ss
Nrest = M * g + m * g + k * ss
amp = (ss.subs(t, 0) - ss.subs(t, sp.pi / w)) / 2
J = m * sp.sqrt(2 * g * h)

Mv, mv, kv, gv, hv = 2.0, 0.5, 40.0, 9.8, 0.3
sv = {M: Mv, m: mv, k: kv, g: gv, h: hv}
# P の運動は数値積分（伸び sP）。N(t) = Mg + k sP（+ Q が床から受ける力）
fP = lambda tt, y: [y[1], (mv * gv - kv * y[0]) / mv]
tau = 40.0
rP = solve_ivp(fP, [0, tau], [2 * mv * gv / kv, 0], dense_output=True, rtol=1e-12, atol=1e-14)
for x in (0.0, 0.13, 0.77):
    assert abs(Mv * gv + kv * rP.sol(x)[0] - float(Nfall.subs({**sv, t: x}))) < 1e-8
ext = [Mv * gv + kv * rP.sol(x)[0] + mv * gv for x in np.linspace(5, 6, 20001)]
assert abs(max(ext) - float(Nrest.subs(sv).subs(t, 0))) < 1e-6 and abs(min(ext) - (Mv + mv) * gv) < 1e-6
# Q の着地：床を硬いばね＋ダンパーとして、床が Q から受ける力の力積を数値で求める
Kf, Cf = 4e6, 2e3
tf = np.sqrt(2 * hv / gv)
def fQ(tt, y):
    Ff = max(Kf * (-y[0]) - Cf * y[1], 0.0) if y[0] < 0 else 0.0
    return [y[1], -gv + Ff / mv, Ff]
rQ = solve_ivp(fQ, [0, tf + 0.2], [hv, 0, 0], rtol=1e-10, atol=1e-13, max_step=1e-5)
impn = rQ.y[2, -1] - mv * gv * (tf + 0.2 - tf)      # 静止後の支え（mg）の分を除く
assert abs(impn / float(J.subs(sv)) - 1) < 2e-3 and abs(rQ.y[1, -1]) < 1e-6
# 時間平均：∫N dt = ∫(Mg + k sP) dt + ∫(床が Q から受ける力) dt
ts = np.linspace(0, tau, 400001)
intP = np.trapezoid(Mv * gv + kv * rP.sol(ts)[0], ts)
intQ = rQ.y[2, -1] + mv * gv * (tau - (tf + 0.2))
avg = (intP + intQ) / tau
assert abs(avg / ((Mv + 2 * mv) * gv) - 1) < 3e-3

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 2.0, m: 0.5, k: 40, g: 9.8, h: 0.3, t: 0.21}, {M: 0.7, m: 1.3, k: 9, g: 9.8, h: 1.1, t: 1.7}]
vals = [{**v, sp.Symbol('omega'): float(sp.sqrt(v[k] / v[m]))} for v in vals]
check(__file__, [('1', '切る直前', (M + 2 * m) * g), ('1', '切った直後', Nfall.subs(t, 0)), ('2', '振幅', amp), ('2', '周期', 2 * sp.pi / w),
                 ('2', 'N', Nfall), ('3', '力積の大きさ', J), ('3', '最大値', sp.Max(*[Nrest.subs(t, x) for x in (0, sp.pi / w)])),
                 ('3', '最小値', sp.Min(*[Nrest.subs(t, x) for x in (0, sp.pi / w)]))], vals=vals)

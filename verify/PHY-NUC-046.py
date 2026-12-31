# ヘリウムの2電子模型：力のつり合いと量子条件を SymPy で連立して解き，エネルギーを各項の和で組み立てる．ラマンは光子のエネルギー保存から
import sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

m, e, k, h, r, v = sp.symbols('m e k h r v', positive=True)
# 電子1の位置 (r,0)，電子2 (-r,0)，原子核 (0,0)：x 方向の力をベクトルで
Fx = -k*(2*e)*e/r**2 + k*e*e/(2*r)**2          # 原子核から（−x 向き）＋もう一方の電子から（+x 向き）
force = -Fx
sol = sp.solve([m*v**2/r - force, m*v*r - h/(2*sp.pi)], [r, v], dict=True)[0]
a0 = h**2/(4*sp.pi**2*m*k*e**2); EH = k*e**2/(2*a0)
r_s = sol[r]; v_s = sol[v]
KE = 2*sp.Rational(1, 2)*m*v_s**2
PE = -2*k*2*e**2/r_s + k*e**2/(2*r_s)
E = sp.simplify(KE + PE)
a_0, E_H = sp.symbols('a_0 E_H', positive=True)
r_ratio = sp.simplify(r_s/a0); E_ratio = sp.simplify(E/EH)
assert r_ratio == sp.Rational(4, 7) and E_ratio == sp.Rational(-49, 8)
I_ratio = -4 - E_ratio
# ラマン
li, ls = 480.0, 540.0
dE = 1240*(1/li - 1/ls); nu = 3.0e8*(1/li - 1/ls)*1e9
la = 1/(1/li + (1/li - 1/ls))
vals = [{r: 1.3, k: 0.7, e: 1.1, a_0: 0.9, E_H: 2.3}, {r: 0.5, k: 2.0, e: 0.6, a_0: 1.7, E_H: 0.4}]
check(__file__, [('1', '力', force), ('1', 'r', r_ratio*a_0), ('2', 'E', E_ratio*E_H), ('2', 'Eの値', float(E_ratio)*13.6),
                 ('3', '電離エネルギー', I_ratio*E_H), ('3', '値', float(I_ratio)*13.6),
                 ('4', 'ΔE', dE), ('4', 'ν', nu), ('4', 'λ_a', la)], vals=vals, tol=1e-2)

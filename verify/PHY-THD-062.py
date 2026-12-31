# フェーン：c_p dT + g dz = L dw を高さごとに数値で積分し，各地点の温度と凝結量を求める
import numpy as np, sympy as sp
cp, g, L = 1.0e3, 9.8, 2.5e6
# (1) 記号：第1法則 + 状態方程式 + 静水圧 から Γ_d
R, M, T, p, dz = sp.symbols('R M T p dz', positive=True)
dT = sp.Symbol('dT'); v = R*T/(M*p)
dp = -(1/v)*sp.Symbol('gg')*dz                           # Δp = -ρ g Δz
dv = sp.diff(v, T)*dT + sp.diff(v, p)*dp
sol = sp.solve(sp.Eq(sp.Rational(5, 2)*R/M*dT + p*dv, 0), dT)[0]
assert sp.simplify(sol + sp.Symbol('gg')*dz/(sp.Rational(7, 2)*R/M)) == 0
Gd = g/cp
# (2)(3) 数値積分（1 m 刻み）
Tz = 20.0; w = 0.0
for z in range(0, 500): Tz -= Gd
Tbase = Tz
for z in range(500, 3000):
    Tz -= 5.8e-3
    w += (cp*(-5.8e-3) + g)/L                             # L dw = c_p dT + g dz
Ttop = Tz
for z in range(3000, 0, -1): Tz += Gd
print(Gd, Tbase, Ttop, Tz, w*1e3)
assert abs((Tz - 20.0) - L*w/cp) < 1e-9
cps, gs, Ls, ws = sp.symbols('c_p g L w', positive=True)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Γ_d', gs/cps), ('1', 'Γ_dの値', Gd), ('2', '凝結した水', w*1e3), ('3', '雲底', Tbase), ('3', '山頂', Ttop), ('3', '風下', Tz),
                 ('4', '温度差', Ls*ws/cps)], vals=[{cps: 1.0e3, gs: 9.8, Ls: 2.5e6, ws: 4e-3}, {cps: 1.3, gs: 2.1, Ls: 0.7, ws: 1.9}], tol=1e-6)

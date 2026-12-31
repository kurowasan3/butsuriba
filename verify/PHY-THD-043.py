# ボンベ：半球のつり合いを数値積分（壁の各部分が受ける圧力の z 成分）で確かめ，充填は小さな塊に分けた数値シミュレーションで温度を求める
import math, sympy as sp
from scipy.integrate import quad
# (1) 半球の内面に圧力 p がはたらくときの合力（z 成分）= p π r^2 を面積分で確認
pp, rr = 2.0, 0.7
Fz = quad(lambda th: pp * math.cos(th) * 2 * math.pi * rr * math.sin(th) * rr, 0, math.pi / 2)[0]
assert abs(Fz - pp * math.pi * rr ** 2) < 1e-9
# (3) 真空の容器に小分けに詰める：各塊 dn は p_s V_s = dn R T_s の仕事をされて入り，容器内と混ざる
def fill(N=200000, Ts=1.0, ps=1.0, V=1.0, R=1.0, Cv=2.5):
    n = 0.0; U = 0.0
    while True:
        p = R * U / (Cv * V) if n else 0.0          # U = Cv n T → p = n R T / V = R U/(Cv V)
        if p >= ps: break
        dn = ps * V / (R * Ts) / N
        U += dn * (Cv * Ts + R * Ts); n += dn
    return U / (Cv * n), n
Tf, nfast = fill()
nslow = 1.0                                          # p_s V /(R T_s)
r = lambda x: float(f'{x:.2g}')
ratio2 = 3 * 8.3 * 300 * 8.0e3 / (2 * 3.2e-2 * 6.0e8)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
p, rad, rw, sg, R, T, M, Ts, ps = sp.symbols('p r ρ_w σ R T M T_s p_s', positive=True)
t = p * rad / (2 * sg); mw = 4 * sp.pi * rad ** 2 * t * rw
n = p * (sp.Rational(4, 3) * sp.pi * rad ** 3) / (R * T)
check(__file__, [('1', 't', t), ('1', 'm_w', mw), ('2', '比', sp.simplify(mw / (n * M))), ('2', '比の値', r(ratio2)),
                 ('3', 'T_f', Tf * Ts), ('3', 'p', ps * Tf ** -1), ('4', '量の比', nfast / nslow), ('4', '比の値', r(ratio2 / (nfast / nslow)))],
      vals=[{p: 2e7, rad: 0.1, rw: 8000, sg: 6e8, R: 8.31, T: 290, M: 0.032, Ts: 300, ps: 1.5e7},
            {p: 5e6, rad: 0.3, rw: 2700, sg: 3e8, R: 8.31, T: 250, M: 0.028, Ts: 280, ps: 2e7}], tol=1e-4)

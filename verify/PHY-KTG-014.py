# [I] 回転する環の気体：各部分の運動量を数値で足し合わせ，エネルギー保存から温度上昇
# [II] マクスウェル分布から分子を乱数で作り，時刻 τ に半径 a の中に残る分子の割合と平均の運動エネルギーを数える
import numpy as np, sympy as sp
n, M, r, w, R, T0, MA, a, tau = sp.symbols('n M r omega R T_0 M_Ar a tau', positive=True)
# [I]
th = np.linspace(0, 2*np.pi, 1000, endpoint=False)
px, py = np.sum(-np.sin(th)), np.sum(np.cos(th))
assert abs(px) < 1e-9 and abs(py) < 1e-9
K = n*M*(r*w)**2/2
dT = sp.solve(sp.Eq(sp.Rational(3, 2)*n*R*sp.Symbol('x'), K), sp.Symbol('x'))[0]
ratio = (T0 + dT)/T0
# [II] モンテカルロ（a/τ が熱速度より十分小さい条件で）
rng = np.random.default_rng(0)
def mc(Mv, Tv, av, tv, N=4_000_000, Rv=8.3):
    s = np.sqrt(Rv*Tv/Mv)
    v = rng.normal(0, s, (N, 3)); sp2 = (v**2).sum(1)
    inside = sp2 < (av/tv)**2
    frac = inside.mean(); Tp = Mv*sp2[inside].mean()/(3*Rv)
    return frac, Tp
for Mv, Tv, av, tv in [(0.04, 300.0, 0.5, 0.01), (0.04, 600.0, 0.5, 0.01)]:
    frac, Tp = mc(Mv, Tv, av, tv)
    f_th = 4*np.pi/3*(av/tv)**3*(Mv/(2*np.pi*8.3*Tv))**1.5
    T_th = Mv*av**2/(5*8.3*tv**2)
    print('MC frac', frac, 'theory', f_th, ' MC T', Tp, 'theory', T_th)
    assert abs(frac/f_th - 1) < 0.06 and abs(Tp/T_th - 1) < 0.03
frac = 4*sp.pi/3*(a/tau)**3*(MA/(2*sp.pi*R*T0))**sp.Rational(3, 2)
Tp = sp.integrate(sp.Symbol('v')**4, (sp.Symbol('v'), 0, a/tau))/sp.integrate(sp.Symbol('v')**2, (sp.Symbol('v'), 0, a/tau))*MA/(3*R)
Tnum = float(Tp.subs({MA: 0.04, a: 0.5, tau: 0.01, R: 8.3}))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{n: 1.3, M: 0.7, r: 1.9, w: 2.3, R: 1.7, T0: 3.1, MA: 0.9, a: 1.4, tau: 0.6}, {n: 2.2, M: 1.1, r: 0.8, w: 0.5, R: 2.9, T0: 1.2, MA: 2.4, a: 0.3, tau: 1.7}]
check(__file__, [('1', 'K', K), ('1', '運動量の大きさ', 0), ('2', 'ΔT', dT), ('2', '圧力の倍率', ratio),
                 ('3', '速さの上限', a/tau), ('3', '割合', frac), ('4', "T'", Tp), ('4', "T'の値", round(Tnum, 1)),
                 ('5', "T'の倍率", Tp.subs(T0, 2*T0)/Tp), ('5', '分子の数の倍率', frac.subs(T0, 2*T0)/frac)], vals=vals, tol=1e-6)

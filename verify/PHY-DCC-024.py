# PHY-DCC-024 検算：ブリッジの電位を厳密な分圧で計算し，微小量の近似式・各回路の出力と比べる
import sys, pathlib
import sympy as sp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

V0, K, nu, F, S, Y, eps, eta, R0 = sp.symbols('V_0 K nu F S Y epsilon eta R_0', positive=True)
da, db, dc, dd, t = sp.symbols('delta_a delta_b delta_c delta_d t')
def bridge(a, b, c, d):     # 厳密な D に対する B の電位
    Ra, Rb, Rc, Rd = [R0*(1 + x) for x in (a, b, c, d)]
    return V0*Rb/(Ra + Rb) - V0*Rd/(Rc + Rd)
# (1) 1次の展開
lin = sp.series(bridge(t*da, t*db, t*dc, t*dd), t, 0, 2).removeO().subs(t, 1)
v1 = V0*(db - da + dc - dd)/4
assert sp.simplify(lin - v1) == 0
# (2)
e0 = F/(S*Y)
g = lambda ax, front, et=0: K*(1 + (et if front else -et))*e0*(1 if ax else -nu)
v2 = sp.series(bridge(t*g(0, 1), t*g(1, 1), t*g(1, 0), t*g(0, 0)), t, 0, 2).removeO().subs(t, 1)
num = dict(V0=5.0, K=2.0, nu=0.30, F=4.0e4, S=2.0e-4, Y=2.0e11)
v2n = float(bridge(*[g(*x).subs({K: 2.0, nu: 0.3, F: 4e4, S: 2e-4, Y: 2e11}) for x in ((0, 1), (1, 1), (1, 0), (0, 0))]).subs({V0: 5.0, R0: 1}))
print('v exact =', v2n)
# (3) 温度：全辺に β ΔT を足すと厳密に（2次まで含めても）ほぼ変わらない；1/4 ブリッジでの見かけの力
bT = sp.Rational(1, 10**5)*5
full = [g(0, 1), g(1, 1), g(1, 0), g(0, 0)]
sub = {K: 2, nu: sp.Rational(3, 10), F: 40000, S: sp.Rational(2, 10**4), Y: 2*10**11, V0: 5, R0: 1}
dv = float((bridge(*[x + bT for x in full]) - bridge(*full)).subs(sub))
assert abs(dv) < 1e-3*v2n, dv
vq = V0/4*K*F/(S*Y)                       # 1/4 ブリッジの読みとり式
Fq = sp.solve(sp.Eq(vq, V0/4*bT), F)[0].subs(sub)
# (4) 曲げ：図2の回路（1次）は η によらない；入れかえ回路
gb = lambda ax, front: K*(1 + (eta if front else -eta))*eps*(1 if ax else -nu)
lin_b = sp.series(bridge(t*gb(0, 1), t*gb(1, 1), t*gb(1, 0), t*gb(0, 0)), t, 0, 2).removeO().subs(t, 1)
assert sp.diff(sp.simplify(lin_b), eta) == 0
vsw = sp.simplify(sp.series(bridge(t*gb(1, 0), t*gb(1, 1), t*gb(0, 1), t*gb(0, 0)), t, 0, 2).removeO().subs(t, 1))
# (5) 比から η を数値で解く
etan = sp.nsolve(sp.simplify(vsw/lin_b).subs({nu: 0.3}) - 0.70/6.5, eta, 0.1)
check(__file__, [('1', 'v', v1), ('2', 'v', v2), ('2', 'vの値', v2n), ('3', '見かけの力', Fq), ("4", "v'", vsw), ('5', 'η', etan)],
      vals=[{V0: 5.0, K: 2.0, nu: 0.3, F: 4e4, S: 2e-4, Y: 2e11, eps: 1e-3, eta: 0.2, da: 0.01, db: 0.02, dc: -0.03, dd: 0.004},
            {V0: 1.3, K: 2.7, nu: 0.21, F: 3e3, S: 1e-4, Y: 7e10, eps: 4e-4, eta: 0.5, da: -0.02, db: 0.05, dc: 0.01, dd: 0.03}], tol=1e-2)

# 両面の温度が異なる板：6方向モデルの分子を1グループずつ数え上げて力・エネルギーを求め，登録した答えと照合
import sympy as sp
n, m, u0, S, uA, uB, V, P = sp.symbols('n m u0 S u_A u_B V P', positive=True)
def force(V):
    """板が速度 +V で動くとき，各向きの分子グループの衝突から板が受ける力を足し合わせる"""
    F = 0
    for vx in (u0, -u0, 0, 0, 0, 0):          # 6グループ（x 成分）
        rel = vx - V                           # 板に対する速度
        sgn = rel.subs({u0: 2, V: 1}) if hasattr(rel, 'subs') else rel   # 0<V<u0 の符号
        if sgn > 0:   # 面 A（-x 側）に当たる：板に対して +rel → -u_A
            F += n / 6 * rel * S * m * (rel + uA)
        elif sgn < 0 and vx != 0:  # 面 B に当たる
            F += -n / 6 * (-rel) * S * m * (-rel + uB)
    return sp.expand(F)
F0 = force(0)
FA = n / 6 * u0 * S * m * (u0 + uA)
PA = n / 6 * u0 * S * sp.Rational(1, 2) * m * (uA**2 - u0**2)
FV = force(V)   # 0<V<u0 を仮定（V を正の記号として扱い，vx-V の符号は vx=±u0 で決まる）
assert sp.simplify(FV.subs(V, 0) - F0) == 0
drag = -force(V).subs({uA: u0, uB: u0})
# (4) u_B=u0，P_A=P から u_A を解いて F0 を求める
uAsol = sp.solve(sp.Eq(PA, P), uA)[0]
F4 = sp.simplify(F0.subs(uB, u0).subs(uA, uAsol))
lim = sp.limit(F4, n, sp.oo)
print(F0, FV, drag, F4, lim)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{n: 2.0, m: 1.3, u0: 1.7, S: 0.8, uA: 2.9, uB: 1.1, V: 0.6, P: 3.1}, {n: 0.7, m: 2.2, u0: 3.0, S: 1.6, uA: 4.1, uB: 2.5, V: 1.9, P: 0.4}]

check(__file__, [('1', 'F_A', FA), ('1', 'F_0', F0), ('2', 'P_A', PA), ('3', 'F', FV), ('3', '抵抗力', drag),
                 ('4', 'F_0', F4), ('4', 'nが大きい極限', lim)], vals=vals)

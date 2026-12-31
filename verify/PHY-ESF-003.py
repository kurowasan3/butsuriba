# 電位 V に固定した板 B・検電器 A（対地容量 C0）・スイッチ K：節点 A の電荷保存を連立方程式として解き直す
import sympy as sp
C, C0, C1, V, phi = sp.symbols('C C_0 C_1 V phi', positive=True)
def node(QA, Cab):                       # A の電気量 QA、A–B 容量 Cab のときの A の電位と q_F
    p = sp.solve(sp.Eq(C0*phi + Cab*(phi - V), QA), phi)[0]
    return p, sp.simplify(C0*p)
_, qF1 = node(0, C)                                       # (1)
QA2 = C1*(0 - V)                                          # (2) K を閉じて φ=0
qF2 = C0*0
_, qF3 = node(QA2, C)                                     # (3)
far = sp.limit(qF3, C, 0); near = sp.limit(qF3, C, sp.oo)
assert sp.simplify(qF3.subs(C, C1)) == 0                  # K を操作した位置で閉じる
# (4) |far| > |near| ⇔ C1 > C0
for a, b in [(1, 2), (3, 1), (2.5, 2.4)]:
    assert (abs(far.subs({C1: a, V: 1})) > abs(near.subs({C0: b, V: 1}))) == (a > b)
# 電気量の位置：K を閉じた状態で C の A 側極板に -C1 V、C0 の極板に 0
assert sp.simplify(C1*(0 - V) - QA2) == 0
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'q_F', qF1), ('2', '流れこむ電気量', QA2), ('2', 'q_F', qF2), ('3', 'q_F', qF3),
                 ('3', '十分遠いときのq_F', far), ('3', 'C→∞でのq_F', near)],
      vals=[{C: 1.3, C0: 0.7, C1: 2.1, V: 3.3}, {C: 0.4, C0: 2.6, C1: 0.9, V: 1.7}])

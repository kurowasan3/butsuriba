# 真空への流入：小さな塊 dn ずつ A から B へ移す数値計算（A は断熱膨張，各塊は押し出される仕事 p_A v を持ち込み B と混ざる）
import sympy as sp
def sim(N=400000, p0=1.0, V=1.0, R=1.0, T0=1.0, Cv=1.5):
    nA = p0 * V / (R * T0); TA = T0; nB = 0.0; UB = 0.0
    dn = nA / N
    while True:
        pA = nA * R * TA / V; pB = (R * UB / (Cv * V)) if nB else 0.0
        if pB >= pA: break
        # 塊 dn が A から出る：A に残る気体は断熱膨張（T ∝ p^(2/5)）
        nA2 = nA - dn; pA2 = pA * (nA2 / nA) ** (5 / 3)   # pV^γ 一定（残る気体の比体積が nA/nA2 倍）
        TA2 = TA * (pA2 / pA) ** 0.4
        UB += dn * (Cv * TA + R * TA)                       # 押し出される仕事 p v = R T を持ち込む
        nB += dn; nA, TA = nA2, TA2
    pc = nA * R * TA / V
    return pc, TA, UB / (Cv * nB), nA, nB
pc, TA, TB, nA, nB = sim()
dE = 1.5 * nA * (1.0 - TA)
r2 = lambda x: float(f'{x:.2g}')
print(pc, TA, TB)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
p0, T0, V = sp.symbols('p_0 T_0 V', positive=True)
check(__file__, [('1', 'T_1', T0), ('1', 'p_1', p0 / 2), ('2', 'p_c', pc * p0), ('2', 'T_A', TA * T0), ('2', 'T_B', TB * T0),
                 ('3', 'T_A/T_0', r2(TA)), ('3', 'T_B/T_0', r2(TB)), ('4', 'T_f', T0), ("4", "p_A'", nA * p0), ("4", "p_B'", nB * p0),
                 ('5', 'ΔE', dE * p0 * V)], vals=[{p0: 1.3, T0: 300, V: 0.02}, {p0: 0.7, T0: 260, V: 0.5}], tol=2e-4)

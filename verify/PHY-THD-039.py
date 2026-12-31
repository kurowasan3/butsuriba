# 手で押すピストン：手の仕事＝∫(p-p0)S dx を力から直接数値積分し，第一法則の式と照合する
import sympy as sp
from scipy.integrate import quad
p0, V0, T0, S, p = sp.symbols('p_0 V_0 T_0 S p', positive=True)
F = (p - p0) * S                                   # 手の力（つり合い）
def hand(pV, Va, Vb):                              # 体積 Va→Vb の間の手の仕事（数値，p0=V0=1）
    return quad(lambda V: (pV(V) - 1.0), Vb, Va)[0] if Va > Vb else -quad(lambda V: (pV(V) - 1.0), Va, Vb)[0]
W1n = hand(lambda V: 1 / V, 1, 0.5)                # 等温圧縮
W2n = hand(lambda V: V ** (-5 / 3), 1, 0.5)        # 断熱圧縮
W4n = hand(lambda V: 1 / V, 0.5, 1) * 2 / 2        # 冷却後（2p0, V0/2）からの等温膨張：pV=1
Q1n = quad(lambda V: 1 / V, 0.5, 1)[0]
TB = (2 ** (5 / 3) * 0.5)                          # pV に比例
Q3n = 1.5 * (TB - 1)
Wtot = W2n + W4n
assert abs(Wtot - (Q3n - Q1n)) < 1e-9              # 手の仕事の合計＝正味の放熱
print(W1n, W2n, W4n, Wtot)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
k = lambda x: x * p0 * V0
vals = [{p0: 1.3, V0: 0.7, T0: 280, S: 0.02, p: 2.1}, {p0: 0.9, V0: 2.2, T0: 310, S: 0.05, p: 1.4}]
check(__file__, [('1', 'F', F), ('2', 'W_1', k(W1n)), ('2', 'Q_1', k(Q1n)), ('3', 'T_B', (TB) * T0), ('3', 'W_2', k(W2n)),
                 ('4', 'Q_3', k(Q3n)), ('4', 'W_4', k(W4n)), ('5', 'W/(p_0V_0)', float(f'{Wtot:.2g}'))], vals=vals, tol=1e-6)

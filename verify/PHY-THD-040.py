# 2部屋の順次加熱：状態を数値で追い，電熱線の熱量を「その部屋の ΔU＋仕事（∫p dV の数値積分）」で求めて照合
import sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq
g = 5 / 3
# 単位：p0=V0=R=T0=1（1 mol）
def stage(KA, KB, heat, stopV, which):
    """heat 側を加熱，他方は断熱（K 一定）．which の体積が stopV になるまで．戻り値：圧力，各 K"""
    if heat == 'A':   # B 断熱：p = KB / VB^g, VA=2-VB
        VB = 2 - stopV if which == 'A' else stopV
        p = KB / VB ** g; VA = 2 - VB; return p, p * VA ** g, KB, VA, VB
    VA = 2 - stopV if which == 'B' else stopV
    p = KA / VA ** g; VB = 2 - VA; return p, KA, p * VB ** g, VA, VB
def heats(order):
    KA = KB = 1.0; VA = VB = 1.0; Q = {}
    for heat, stopV, which in order:
        p0_, KA0, KB0 = KA * VA ** -g, KA, KB
        VA0, VB0 = VA, VB
        p, KA, KB, VA, VB = stage(KA, KB, heat, stopV, which)
        # 加熱した側の仕事＝相手の断熱変化で相手がされた仕事
        if heat == 'A':
            W = quad(lambda v: KB0 / v ** g, VB, VB0)[0]; dU = 1.5 * (p * VA - p0_ * VA0)
        else:
            W = quad(lambda v: KA0 / v ** g, VA, VA0)[0]; dU = 1.5 * (p * VB - p0_ * VB0)
        Q[heat] = dU + W
        last = (p, VA, VB)
    return Q, last, (KA, KB)
QI, FI, KI = heats([('A', 1.5, 'A'), ('B', 1.0, 'A')])
QII, FII, KII = heats([('B', 1.5, 'B'), ('A', 1.0, 'B')])
assert abs(FI[0] - FII[0]) < 1e-12 and abs(QI['A'] + QI['B'] - QII['A'] - QII['B']) < 1e-9
pM = 2 ** g
print(QI, QII, FI)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
p0, T0, R = sp.symbols('p_0 T_0 R', positive=True)
r2 = lambda x: float(f'{x:.2g}')
check(__file__, [('1', 'p_M', pM * p0), ('1', 'T_AM', pM * 1.5 * T0), ('1', 'T_BM', pM * 0.5 * T0), ('2', 'Q_A', QI['A'] * R * T0),
                 ('3', 'p_F', FI[0] * p0), ('3', 'T_F', FI[0] * T0), ('3', 'Q_B', QI['B'] * R * T0),
                 ('4', "Q_A'", QII['A'] * R * T0), ('4', 'Q_A/(RT_0)', r2(QI['A'])), ('4', "Q_A'/(RT_0)", r2(QII['A']))],
      vals=[{p0: 1.1, T0: 300, R: 8.31}, {p0: 2.3, T0: 250, R: 8.0}])

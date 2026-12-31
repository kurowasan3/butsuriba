# 比熱比の測定とサイクル：表の log P–log V を最小2乗で当てはめて γ を求め，各過程を p dV の数値積分と第1法則で計算して照合
import numpy as np
from scipy.integrate import quad
V = np.array([1.00, 2.00, 4.00, 8.00, 16.0])*1e-3; P = np.array([640, 226, 80.0, 28.3, 10.0])*1e3
g = -np.polyfit(np.log(V), np.log(P), 1)[0]
g = round(g*20)/20                          # 測定誤差を丸める（1.5）
Cv = 1/(g - 1)                              # R を単位として
x = (2.5 - Cv)/(2.5 - 1.5)                  # ヘリウムの割合
def cyc(PA, VA, VB, g):
    Cv = 1/(g - 1); nRTA = PA*VA
    Wab = quad(lambda v: PA*(VA/v)**g, VA, VB)[0]          # 断熱でする仕事
    nRTB = nRTA - Wab/Cv                                    # 第1法則
    Qbc = -quad(lambda v: nRTB/v, VA, VB)[0]                # 等温圧縮で放出
    Qca = Cv*(nRTA - nRTB)
    W = Qca + Qbc
    return Qca, Qbc, W, W/Qca, 1 - nRTB/nRTA
Qca, Qbc, W, eta, etaC = cyc(640e3, 1e-3, 16e-3, g)
etaHe = cyc(640e3, 1e-3, 16e-3, 5/3)[3]
print(g, Cv, x, Qca, Qbc, W, eta, etaC, etaHe)
r2 = lambda v: float(f'{v:.2g}')
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'γ', g), ('2', '定積モル比熱', lambda s: Cv*s['R']), ('2', 'ヘリウムの割合', x), ('3', 'Q_CA', r2(Qca)), ('3', 'Q_BC', r2(Qbc)),
                 ('4', 'W', r2(W)), ('4', 'η', r2(eta)), ('4', 'η_C', r2(etaC)), ('5', 'η', r2(etaHe))], vals={'R': 1.3}, tol=1e-9)

# 海風のサイクル：各過程を p–V の経路として細かく刻み，dQ = n C_V dT + p dV を数値で足し合わせて熱量・効率を求めて照合
import numpy as np
from scipy.integrate import quad
R = 1.0
def heats(n, Ts, TL, TC, p0=1.0):
    g = 1.4; Cv = 2.5*R
    p1 = p0*(TC/TL)**(g/(g-1))                       # 断熱線 pV^γ=一定 の上で B と C を結ぶ（数値で確かめる）
    VB = n*R*TL/p0; VC = n*R*TC/p1
    assert abs(p0*VB**g - p1*VC**g) < 1e-9*p0*VB**g
    def iso_p(p, Ta, Tb):                             # 定圧：dQ = n Cv dT + p dV を V で積分
        Va, Vb = n*R*Ta/p, n*R*Tb/p
        return quad(lambda V: Cv/R*p + p, Va, Vb)[0]   # n Cv dT = Cv/R p dV
    QAB = iso_p(p0, Ts, TL); QCD = iso_p(p1, TC, Ts)
    VD, VA = n*R*Ts/p1, n*R*Ts/p0
    QDA = quad(lambda V: n*R*Ts/V, VD, VA)[0]           # 等温：dQ = p dV
    W = quad(lambda V: n*R*TL/VB**0*0 + p0*VB**g/V**g, VB, VC)[0]  # 断熱で外にする仕事
    Wnet = (VB - VA)*p0 + W + (VD - VC)*p1 + quad(lambda V: n*R*Ts/V, VD, VA)[0]
    return QAB, QCD, QDA, Wnet, p0/p1
vals = [dict(n=1.3, R=1.0, T_s=2.0, T_L=3.1, T_C=2.4), dict(n=0.7, R=1.0, T_s=1.1, T_L=1.9, T_C=1.5)]
f = lambda k: (lambda s: heats(s['n'], s['T_s'], s['T_L'], s['T_C'])[k])
QAB, QCD, QDA, W, r = heats(1.0, 290.0, 330.0, 300.0)
assert abs(W - (QAB + QCD + QDA)) < 1e-6*QAB
eta = W/QAB; etaC = 1 - 290/330
eps = 1e-3; q = heats(1.0, 1.0, 1 + eps, 1.0)
print(eta, etaC, q[3]/q[0]/eps)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'p_0/p_1', f(4)), ('2', 'Q_AB', f(0)), ('2', 'Q_CD', f(1)), ('2', 'Q_DA', f(2))], vals=vals, tol=1e-6,
      skip={('3', 'η'): '下で照合', ('3', 'η_C'): '下で照合', ('4', 'η'): '下で照合'})
check(__file__, [('3', 'η', float(f'{eta:.2g}')), ('3', 'η_C', float(f'{etaC:.2g}')), ('4', 'η', lambda s: q[3]/q[0]/eps*float(s['ε']))],
      vals={'ε': 0.3}, tol=2e-3,
      skip={('1', 'p_0/p_1'): '上で照合', ('2', 'Q_AB'): '上で照合', ('2', 'Q_CD'): '上で照合', ('2', 'Q_DA'): '上で照合'})

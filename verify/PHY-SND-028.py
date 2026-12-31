# PHY-SND-028 管楽器と膜の温度変化：音速から閉管の固有振動数を数値で探し（共鳴条件 cos(kL)=0 の最小根），膜は張力から比例で求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import brentq
from anscheck import check

def pipe_f(T, L):
    V = 20 * np.sqrt(T)
    # 閉管：閉端で変位 0，開端で圧力 0 → cos(2πfL/V)=0 の最小の正の根
    return brentq(lambda f: np.cos(2 * np.pi * f * L / V), 1e-6, V / (2 * L) - 1e-9)

T1, T2, L = 289.0, 256.0, 0.50
E, d, am, S1, fd1 = 3.5e9, 2.0e-4, 2.0e-5, 2.2e3, 110.0
dS = E * d * am * (T1 - T2)
fd2 = fd1 * np.sqrt((S1 + dS) / S1)
f_warm = pipe_f(306.25, L)
L_need = brentq(lambda x: pipe_f(306.25, x) - pipe_f(T1, L), 0.3, 0.8)
aw = 4.0e-6
L_cold = L * (1 - aw * (T1 - T2))
rate = abs(pipe_f(T2, L_cold) / pipe_f(T2, L) - 1)
ratio = am * (T1 - T2) / (S1 / (E * d))
check(__file__, [('1', 'f', lambda s: pipe_f(s['T'], s['L'])), ('1', '室内', pipe_f(T1, L)),
                 ('2', '倍率', pipe_f(T2, L) / pipe_f(T1, L)), ('2', '振動数', pipe_f(T2, L)),
                 ('3', 'ΔS', dS), ('3', '振動数', fd2),
                 ('4', '振動数', f_warm), ('4', '長さ', (L_need - L) * 100),
                 ('5', '変化率', rate), ('5', '比', ratio)],
      vals=[{'T': 289.0, 'L': 0.5}, {'T': 300.0, 'L': 0.37}], tol=6e-3)

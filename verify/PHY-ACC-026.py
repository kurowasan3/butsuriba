# ループアンテナ：放射の仕事率の式から放射抵抗を出し（電流の時間平均を数値積分で取る），数値は π を丸めずに計算
import numpy as np, sympy as sp
from scipy.integrate import quad
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

mu0 = 4e-7*np.pi; c = 3.0e8
def Rrad(S, w):
    I0 = 1.0; P = mu0*S**2*w**4*I0**2/(12*np.pi*c**3)
    T = 2*np.pi/w
    mean_i2 = quad(lambda t: (I0*np.sin(w*t))**2, 0, T)[0]/T   # 抵抗での消費 R <i^2>
    return P/mean_i2
f = 3.0e7; w = 2*np.pi*f; S = 0.10; lam = c/f
Rr = Rrad(S, w); print('R_r =', Rr, 320*np.pi**4*(S/lam**2)**2)
assert abs(Rr - 320*np.pi**4*(S/lam**2)**2)/Rr < 2e-3     # μ0 c = 120π の近似の範囲で一致
Lc = 0.40e-6; Rl = 0.050
C = 1/(w**2*Lc); Q = w*Lc/(Rr + Rl); eta = Rr/(Rr + Rl)
Rr2 = Rrad(4*S, w); eta2 = Rr2/(Rr2 + 2*Rl)
print(C, Q, eta, f/Q, eta2, w*Lc/Rr)

m, Ss, ww, cc = sp.symbols('μ_0 S ω c', positive=True)
check(__file__, [('1', 'R_r', m*Ss**2*ww**4/(6*sp.pi*cc**3)), ('2', 'R_rの値', Rr),
                 ('3', 'C', C), ('3', 'Q', Q), ('3', 'η', eta), ('4', 'Δf', f/Q), ('4', "η'", eta2), ('5', 'Q_r', w*Lc/Rr)],
      vals=[{m: 1.3, Ss: 0.7, ww: 2.1, cc: 1.6}, {m: 0.4, Ss: 1.9, ww: 0.8, cc: 0.9}], tol=1.5e-2)

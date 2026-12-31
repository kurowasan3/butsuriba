# リサジュー：各枝の微分方程式を数値積分して X(t), Y(t) を作り，線分になる L を数値で探す。積 X0 Y0 と 45° の ω も直接測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def XY(V0, C, R1, L, R2, w, n=4000):
    f = lambda t, y: [(V0*np.sin(w*t) - y[0]/C)/R1, (V0*np.sin(w*t) - R2*y[1])/L]
    tau = max(C*R1, L/R2); T = 2*np.pi/w; t0 = 40*tau + 3*T
    s = solve_ivp(f, (0, t0 + T), [0, 0], rtol=1e-10, atol=1e-14, dense_output=True, method='DOP853')
    t = np.linspace(t0, t0 + T, n, endpoint=False); q, i = s.sol(t)
    V = V0*np.sin(w*t); VB = V - q/C; VD = R2*i; VP = V/4
    return VB - VP, VD - VP

def corr(L, w):
    X, Y = XY(1.0, 0.10e-6, 1.0e3, L, 2.0e3, w)
    return np.corrcoef(X, Y)[0, 1]
# 線分 ⇔ 相関係数 = ±1。|corr| が最大になる L を探す
from scipy.optimize import minimize_scalar
w = 3.0e3
res = minimize_scalar(lambda L: 1 - abs(corr(L, w)), bounds=(0.1, 2.0), method='bounded', options={'xatol': 1e-6})
Lfound = res.x; print('L =', Lfound, corr(Lfound, w))
assert abs(Lfound - 0.60) < 2e-3
for w2 in [800.0, 2.0e4]:
    assert corr(0.60, w2) < -0.999999          # 周波数を変えても線分（逆位相）
X, Y = XY(1.0, 0.10e-6, 1.0e3, 0.60, 2.0e3, 7.0e3)
X0 = (X.max() - X.min())/2; Y0 = (Y.max() - Y.min())/2
assert abs(X0*Y0 - 3/16) < 1e-4
def diff45(w):
    X, Y = XY(1.0, 0.10e-6, 1.0e3, 0.60, 2.0e3, w); return (X.max() - X.min()) - (Y.max() - Y.min())
w45 = brentq(diff45, 2e3, 2e4, xtol=1); print('ω45 =', w45)
X, Y = XY(1.0, 0.10e-6, 1.0e3, 0.60, 2.0e3, 1.0)   # ω→0
assert abs((X.max() - X.min())/2 - 0.25) < 1e-3 and abs((Y.max() - Y.min())/2 - 0.75) < 1e-3

V0, C, R1, R2, Ls, w_ = sp.symbols('V_0 C R_1 R_2 L ω', positive=True)
xB = w_*C*R1
VB = sp.I*xB/(1 + sp.I*xB)
vals = [{V0: 1.3, C: 0.7, R1: 1.1, R2: 0.6, Ls: 0.9, w_: 1.4}, {V0: 0.5, C: 1.6, R1: 0.4, R2: 2.1, Ls: 0.3, w_: 0.8}]
check(__file__, [('1', 'V_F0', V0*sp.Abs(VB)), ('1', 'tanβ', sp.tan(sp.arg(VB))), ('1', 'tanδ', w_*Ls/R2),
                 ('2', 'L', 3*C*R1*R2), ('2', 'Lの値', Lfound),
                 ('4', 'X_0 Y_0', V0**2*X0*Y0), ('4', 'ω', w45),
                 ('5', 'X_0', V0/4), ('5', 'Y_0', 3*V0/4)], vals=vals, tol=5e-3)

# 一様帯電正方形板：長方形の頂点の電位の閉じた式から各点の電位を直接計算し、
# 帯電した 4 枚を集める仕事は「隣り合う板・対角の板の相互作用エネルギー」を直接積分して求め直す
import numpy as np
from scipy.integrate import dblquad
sig, e0 = 1.0, 1.0
def corner(w, h):   # 長方形 [0,w]x[0,h] がその頂点につくる電位
    if w <= 0 or h <= 0: return 0.0
    return sig/(4*np.pi*e0)*(w*np.arcsinh(h/w) + h*np.arcsinh(w/h))
def Vrect(x, y, x0, x1, y0, y1):   # 長方形 [x0,x1]x[y0,y1] が点 (x,y) につくる電位（符号つき分割）
    def F(X, Y):  # 点から見て (X,Y) 方向の頂点までの符号つき長方形
        sx, sy = np.sign(X), np.sign(Y)
        return sx*sy*corner(abs(X), abs(Y)) if X != 0 and Y != 0 else 0.0
    return F(x1 - x, y1 - y) - F(x0 - x, y1 - y) - F(x1 - x, y0 - y) + F(x0 - x, y0 - y)
a = 1.3
V0 = Vrect(a/2, a/2, 0, a, 0, a)
Vcen2 = Vrect(a, a, 0, 2*a, 0, 2*a)
VA = Vrect(a, a, 0, a, 0, a)
L = lambda x, y: Vrect(x, y, 0, 2*a, 0, 2*a) - Vrect(x, y, a, 2*a, a, 2*a)
VB = L(a, a); VC = L(2*a, 2*a)
def inter(dx, dy):   # 1 辺 a の板 [0,a]^2 と、(dx,dy) だけずらした板の相互作用エネルギー
    val, _ = dblquad(lambda y, x: sig*Vrect(x, y, 0, a, 0, a), dx, dx + a, dy, dy + a, epsabs=1e-9)
    return val
Wadj, Wdiag = inter(a, 0), inter(a, a)
W = 4*Wadj + 2*Wdiag
U, _ = dblquad(lambda y, x: 0.5*sig*Vrect(x, y, 0, a, 0, a), 0, a, 0, a, epsabs=1e-9)
print('V0 =', V0, ' 2a中心/V0 =', Vcen2/V0, ' VA/V0 =', VA/V0, ' VB/V0 =', VB/V0, ' VC/V0 =', VC/V0, ' W/U =', W/U)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 1, Vcen2), ('2', 'V_A', VA), ('3', 'V_B', VB), ('3', 'V_C', VC), ('4', 'W', W)], vals={'V_0': V0, 'U': U}, tol=1e-5)

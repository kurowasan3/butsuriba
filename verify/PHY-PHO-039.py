# PHY-PHO-039：下からの光で支える円柱。鉛直の光線を x ごとに追い，反射・吸収で渡す運動量を x について積分する
import numpy as np, sympy as sp
from scipy.integrate import quad

def force(Ifun, X, R, L, c, mode):
    """円柱の軸が x=X。x の位置の光線（上向き）が円柱の下側に当たる点の法線から運動量の変化を計算"""
    def fx(x, comp):
        s = (x-X)/R
        if abs(s) >= 1: return 0.0
        n = np.array([s, -np.sqrt(1-s*s)])          # 下側の点の外向き法線
        p = np.array([0.0, 1.0])
        dp = (np.array([0, 1.0]) if mode == 'abs' else 2*(-(p @ n))*(-n))   # 円柱が受ける力積（光1単位あたり）
        return Ifun(x)*L/c*dp[comp]
    return [quad(lambda x: fx(x, k), X-R, X+R, limit=200, epsabs=1e-13, epsrel=1e-12)[0] for k in (0, 1)]

I, R, L, c, M, g, I0, l = sp.symbols('I R L c M g I_0 l', positive=True)
sets = [{I: 1.3, R: 0.7, L: 2.1, c: 3.4, M: 0.9, g: 1.6, I0: 2.2, l: 40.0}, {I: 0.6, R: 1.5, L: 0.8, c: 1.9, M: 2.3, g: 0.7, I0: 0.9, l: 70.0}]
v = lambda s, *k: [float(s[x]) for x in k]
Fa = lambda s: force(lambda x: v(s, I)[0], 0, *v(s, R, L, c), 'abs')[1]
Fr = lambda s: force(lambda x: v(s, I)[0], 0, *v(s, R, L, c), 'ref')[1]
def Fx_lin(s):
    i0, ll = v(s, I0, l)
    Fm = force(lambda x: i0*(1+x/ll), 0.37, *v(s, R, L, c), 'ref')
    Fb = force(lambda x: i0*(1+x/ll), 0.37, *v(s, R, L, c), 'abs')
    assert abs(Fb[0]) < 1e-12 and Fm[0] < 0                  # 黒い円柱は 0，反射は x の負の向き
    return -Fm[0]
def stiff(s, sign):
    i0, ll, RR, LL, cc = v(s, I0, l, R, L, c); h = 1e-3*ll
    F = lambda X: force(lambda x: i0*(1+sign*x*x/ll**2), X, RR, LL, cc, 'ref')[0]
    return -(F(h)-F(-h))/(2*h)
def I0lev(s):  # 浮かせる I0：R^2/l^2 を無視（l→大）して数値で
    MM, gg, RR, LL, cc = v(s, M, g, R, L, c)
    return MM*gg/force(lambda x: 1.0, 0, RR, LL, cc, 'ref')[1]
def Tper(s):
    s2 = dict(s); s2[I0] = I0lev(s); return 2*np.pi*np.sqrt(float(s[M])/stiff(s2, +1))
def tau(s):
    s2 = dict(s); s2[I0] = I0lev(s); K = stiff(s2, -1); assert K < 0; return np.sqrt(float(s[M])/(-K))
# 吸収する円柱は 2次の分布でも水平の力が 0
ss = sets[0]; assert abs(force(lambda x: 2*(1-x*x/9), 0.3, 0.7, 2.1, 3.4, 'abs')[0]) < 1e-12

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
Ia = lambda s: float(s[M])*float(s[g])/(Fa(s)/float(s[I]))
check(__file__, [('1', 'F_a', Fa), ('1', 'I_a', Ia), ('2', 'F_r', Fr), ('2', '比', lambda s: Fr(s)/Fa(s)),
                 ('3', 'F_x', Fx_lin), ('4', 'I_0', I0lev), ('4', 'T', Tper), ('5', 'τ', tau)], vals=sets, tol=1e-6)

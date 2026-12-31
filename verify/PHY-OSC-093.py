# PHY-OSC-093 : 脱水ドラムの水滴（必要な向心力と表面張力の最大値の比較を数値で走査して境目を求める）
import numpy as np, sympy as sp, sys, pathlib
from scipy.optimize import brentq
gam, rho, r, R, w, g, wc = sp.symbols('gamma rho r R omega g omega_c', positive=True)
def need(wv, rv, Rv, rhov, extra_g=0.0):
    m = 4/3*np.pi*rv**3*rhov
    return m*wv**2*Rv + m*extra_g          # 円運動に必要な中心向きの力（最下点では +mg）
def wcrit(gv, rhov, rv, Rv, extra_g=0.0):
    return brentq(lambda wv: need(wv, rv, Rv, rhov, extra_g) - 2*np.pi*rv*gv, 1e-6, 1e6, xtol=1e-14, rtol=1e-14)
w2 = wcrit(7.2e-2, 1.0e3, 1.0e-3, 0.27)
print('wc', w2)
assert abs(w2 - 20) < 1e-9
wspin = 2*np.pi*1200/60
rmin = brentq(lambda rv: wcrit(7.2e-2, 1.0e3, rv, 0.27) - wspin, 1e-6, 1e-2, xtol=1e-16)
rmin2 = brentq(lambda rv: wcrit(7.2e-2, 1.0e3, rv, 0.27) - 2*wspin, 1e-6, 1e-2, xtol=1e-16)
print('rmin mm', rmin*1e3, rmin2/rmin)
# ドラム式：各位置 θ で必要な力 m ω² R − m g cosθ（θ は最上点から）→ 最大は最下点
th = np.linspace(0, 2*np.pi, 721); mreq = 20**2*0.27 - 9.8*np.cos(th)
assert np.argmax(mreq) == 360
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{gam: 0.072, rho: 1000.0, r: 1e-3, R: 0.27, w: 30.0, g: 9.8, wc: 25.0}, {gam: 0.05, rho: 800.0, r: 3e-4, R: 0.4, w: 9.0, g: 9.8, wc: 12.0}]
check(__file__, [('1', 'ω_c', lambda s: wcrit(s[gam], s[rho], s[r], s[R])), ('2', 'ω_c', w2),
                 ('3', 'r_min', rmin*1e3), ('3', '倍率', rmin2/rmin),
                 ('4', 'ω_b', lambda s: brentq(lambda wv: wv**2*s[R] + s[g] - s[wc]**2*s[R], 0, 1e4)),
                 ('5', '速さ', w*R)], vals=vals, tol=1e-2)

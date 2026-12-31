# PHY-PHO-029：電子線バイプリズムの縞の本数（光線を追って重なる幅を，2つの波の位相差から縞の間隔を求める）
import sympy as sp, numpy as np

def land(y, a, b, al, side):
    """導線の位置で高さ y を通った電子のスクリーン上の高さ（導線の側へ角 al 曲がる。角は tan で厳密に）"""
    th = np.arctan(y/a) - side*al
    return y + b*np.tan(th)

def overlap(a, b, r, al):
    ys = np.concatenate([np.linspace(r, r*50+b*al*20, 200001)])
    up = land(ys, a, b, al, +1).min()          # 上側の電子が届く最も低い位置
    dn = -up                                     # 下側は対称
    return dn-up

def spacing(a, b, al, lam):
    """仮想光源（導線の位置で曲がった光線を S の面まで延長）からの球面波の位相差で縞の間隔を求める"""
    yv = a*np.tan(al)                            # y→0 の光線の延長が S の面で作る高さ（近軸）
    L = a+b
    Y = np.linspace(-3e-3*L*lam/(2*yv), 3e-3*L*lam/(2*yv), 3)
    ph = lambda Y: 2*np.pi/lam*(np.hypot(L, Y-yv)-np.hypot(L, Y+yv))
    return abs(2*np.pi*(Y[2]-Y[0])/(ph(Y[2])-ph(Y[0])))

a_, b_, r_, ka, lam0, V0 = 0.10, 0.40, 0.20e-6, 0.20, 8.7e-12, 2.0e4
def Nof(Vf, V0v):
    al = ka*Vf/V0v; lam = lam0*np.sqrt(V0/V0v)
    return overlap(a_, b_, r_, al)/spacing(a_, b_, al, lam), spacing(a_, b_, al, lam)
N1, s1 = Nof(5.0, V0); N2, _ = Nof(10.0, V0); N3, s3 = Nof(5.0, 8.0e4)
from scipy.optimize import brentq
Vth = brentq(lambda Vf: overlap(a_, b_, r_, ka*Vf/V0), 0.01, 3)
# 大きい V_f での指数
Na, _ = Nof(400.0, V0); Nb, _ = Nof(800.0, V0); expo = np.log2(Nb/Na)
print(f'N1={N1:.2f} N2={N2:.1f} N3={N3:.2f} s3/s1={s3/s1:.4f} V_th={Vth:.4f} 指数={expo:.3f}')

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
h, m, e, V0s, a, b, r, al, lam = sp.symbols('h m e V_0 a b r alpha lambda', positive=True)
sets = [{h: 1.1, m: 0.7, e: 1.3, V0s: 2.2, a: 1.0, b: 3.0, r: 0.001, al: 0.01, lam: 1e-5},
        {h: 0.5, m: 1.9, e: 0.6, V0s: 0.8, a: 2.0, b: 5.0, r: 0.002, al: 0.02, lam: 3e-5}]
def F(f): return lambda s: f(*(float(s[k]) for k in (a, b, r, al, lam)))
check(__file__, [('1', 'λ', lambda s: float(s[h])/np.sqrt(2*float(s[m])*float(s[e])*float(s[V0s]))),
                 ('2', 'd', F(lambda a, b, r, al, lam: 2*a*np.tan(al))),
                 ('2', 's', F(lambda a, b, r, al, lam: spacing(a, b, al, lam))),
                 ('3', 'W', F(lambda a, b, r, al, lam: overlap(a, b, r, al))),
                 ('3', 'N', F(lambda a, b, r, al, lam: overlap(a, b, r, al)/spacing(a, b, al, lam)))], vals=sets, tol=3e-3,
      skip={(p, k): '下で数値として照合' for p, k in [('3', 'V_f'), ('4', 'N_1'), ('4', 'N_2'), ('4', '乗'), ('5', '倍'), ('5', 'N_3')]})
check(__file__, [('3', 'V_f', Vth), ('4', 'N_1', N1), ('4', 'N_2', N2), ('4', '乗', expo), ('5', '倍', s3/s1), ('5', 'N_3', N3)], vals={}, tol=3e-2,
      skip={(p, k): '上で照合' for p, k in [('1', 'λ'), ('2', 'd'), ('2', 's'), ('3', 'W'), ('3', 'N')]})

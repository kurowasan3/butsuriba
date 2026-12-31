# PHY-PHO-018：レーザーと向かい合うイオンの共鳴吸収（電圧の走査・同位体・振動数の走査）
# 共鳴条件 f(1+v/c)=f0 を数値で解き，K0 を 0〜ε で動かして範囲の幅を直接求める
import sympy as sp, numpy as np
from scipy.optimize import brentq
m, e, c, f, f0, eps, U0 = sp.symbols('m e c f f_0 epsilon U_0', positive=True)

def U_res(mv, ev, cv, fv, f0v, K0=0.0):
    # 電圧 U を数値で探す：加速後の速さで受ける振動数が f0 になる U
    g = lambda U: fv*(1+np.sqrt(2*(ev*U+K0)/mv)/cv)-f0v
    return brentq(g, -K0/ev+1e-15, 1e6*mv*cv**2/ev)

sets = [{m: 1.3, e: 0.7, c: 50.0, f: 2.0, f0: 2.3, eps: 0.02, U0: 40.0},
        {m: 0.6, e: 1.9, c: 80.0, f: 1.1, f0: 1.4, eps: 0.05, U0: 25.0}]
Ur_num = lambda s: U_res(*(float(s[k]) for k in (m, e, c, f, f0)))
dU_num = lambda s: Ur_num(s)-U_res(*(float(s[k]) for k in (m, e, c, f, f0)), K0=float(s[eps]))

# (4) 1次の近似：共鳴振動数 f0(1-v/c) の K0 による変化（ε→0 での微分）を数値微分で
def df_num(s):
    mv, ev, cv, f0v, Uv, ep = (float(s[k]) for k in (m, e, c, f0, U0, eps))
    fr = lambda K0: f0v*(1-np.sqrt(2*(ev*Uv+K0)/mv)/cv)
    h = 1e-6*ev*Uv
    return -(fr(h)-fr(-h))/(2*h)*ep

# 数値：ε=0.10 eV, U0=1.0 kV（質量40 u のイオン, f0 は任意）。厳密な共鳴式 f0/(1+v/c) で幅の比
uu, qe, cc = 1.6605e-27, 1.602e-19, 2.998e8
M = 40*uu; F0 = 5e14
fr = lambda K: F0/(1+np.sqrt(2*K/M)/cc)
ratio = (fr(qe*1000)-fr(qe*1000+0.10*qe))/(fr(0)-fr(0.10*qe))
print('幅の比（厳密）=', ratio)
massB = 40*3.150/3.000
print('B の質量数 =', massB)

# (5)(ii) Q の2通りの計算が一致すること
for s in sets:
    mv, ev, cv, f0v, Uv, ep = (float(s[k]) for k in (m, e, c, f0, U0, eps)); dl = 1e-4*mv
    v0 = np.sqrt(2*ev*Uv/mv); fv = f0v/(1+v0/cv)
    QU = (U_res(mv+dl, ev, cv, fv, f0v)-U_res(mv, ev, cv, fv, f0v))/(ep/ev)
    vB = np.sqrt(2*ev*Uv/(mv+dl))
    Qf = (f0v*(1-vB/cv)-f0v*(1-v0/cv))/df_num(s)   # 1次の近似の共鳴振動数
    want = ev*Uv*dl/(mv*ep)
    assert abs(QU/want-1) < 1e-3 and abs(Qf/want-1) < 2e-3, (QU, Qf, want)
print('(5)(ii) Q は2つの方法で一致')

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'U_r', Ur_num), ('2', 'ΔU', dU_num), ('4', 'Δf', df_num)], vals=sets, tol=1e-6,
      skip={('3', '質量数'): '下で別に照合', ('4', '比'): '下で別に照合'})
check(__file__, [('3', '質量数', massB), ('4', '比', ratio)], vals={}, tol=2e-3,
      skip={('1', 'U_r'): '上で照合', ('2', 'ΔU'): '上で照合', ('4', 'Δf'): '上で照合'})

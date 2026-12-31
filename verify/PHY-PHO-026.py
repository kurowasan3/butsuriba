# PHY-PHO-026：ブラッグ反射の強さの温度変化（デバイ・ワラー因子）から熱振動を求める
import sympy as sp, numpy as np
# (1) ブラッグの条件から q を数値で：いくつかの λ で q が同じになることも確かめる
def q_bragg(n, d, lam):
    th = np.arcsin(n*lam/(2*d)); return 4*np.pi/lam*np.sin(th)
for lam in (0.05, 0.11, 0.17):
    assert abs(q_bragg(2, 0.37, lam)-q_bragg(2, 0.37, 0.03)) < 1e-12
# (2) 位置エネルギーの平均＝kT/2 をボルツマン分布で数値積分して確かめる
kB_, T_, M_, w_ = 1.3, 0.8, 2.1, 1.7
u = np.linspace(-20, 20, 200001); wgt = np.exp(-0.5*M_*w_**2*u**2/(kB_*T_))
u2_num = np.trapezoid(u**2*wgt, u)/np.trapezoid(wgt, u)
assert abs(u2_num/(kB_*T_/(M_*w_**2))-1) < 1e-8

# 数値
kB, hb, M, d = 1.38e-23, 1.05e-34, 4.5e-26, 0.20e-9
q2 = (2*np.pi*2/d)**2
lnr = np.log(0.787)
u2_300 = -lnr/q2*300/(600-300)
w = np.sqrt(kB*300/(u2_300*M))
r4 = np.exp(4*lnr)
a = 0.28e-9
# 融点：3<u^2> = (0.1 a)^2 となる T を数値で解く
from scipy.optimize import brentq
Tm = brentq(lambda T: 3*kB*T/(M*w**2)-(0.1*a)**2, 1, 1e5)
# 零点振動：量子的な <u^2> = (ħ/2Mω) coth(ħω/2kT)（ボルツマン分布の準位で平均）
def u2_q(T, nmax=4000):
    En = hb*w*(np.arange(nmax)+0.5); p = np.exp(-(En-En[0])/(kB*T)); p /= p.sum()
    return np.sum(p*(np.arange(nmax)+0.5))*hb/(M*w)   # <u^2>=E/(Mω^2) の平均
u20 = u2_q(1e-3)
Tstar = brentq(lambda T: kB*T/(M*w**2)-u20, 1, 1e4)
assert u2_q(600)/(kB*600/(M*w**2)) < 1.03            # 高温では古典の値に近い
print(f'rms={np.sqrt(u2_300):.3e} ω={w:.3e} 4次の比={r4:.3f} Tm={Tm:.4g} T*={Tstar:.4g}')

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
n, dd, kBs, Ts, Ms, ws, hs = sp.symbols('n d k_B T M omega h', positive=True)
sets = [{n: 3, dd: 0.7, kBs: 1.3, Ts: 2.2, Ms: 0.9, ws: 1.4, hs: 0.6}, {n: 2, dd: 1.9, kBs: 0.5, Ts: 0.8, Ms: 2.4, ws: 0.6, hs: 1.7}]
qf = lambda s: q_bragg(int(s[n]), float(s[dd]), 0.1*float(s[dd]))
check(__file__, [('1', 'q', qf), ('2', '⟨u^2⟩', kBs*Ts/(Ms*ws**2)), ('5', '⟨u^2⟩_0', hs/(4*sp.pi*Ms*ws))], vals=sets,
      skip={(p, k): '下で数値として照合' for p, k in [('3', '√⟨u^2⟩'), ('3', 'ω'), ('3', '倍'), ('4', '融点'), ('5', 'T^*')]})
check(__file__, [('3', '√⟨u^2⟩', np.sqrt(u2_300)), ('3', 'ω', w), ('3', '倍', r4), ('4', '融点', Tm), ('5', 'T^*', Tstar)], vals={}, tol=2.5e-2,
      skip={('1', 'q'): '上で照合', ('2', '⟨u^2⟩'): '上で照合', ('5', '⟨u^2⟩_0'): '上で照合'})

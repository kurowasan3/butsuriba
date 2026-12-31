# 等温大気の空気塊：静水圧の式を数値積分して H を，断熱変化を数値で，浮力と重力から加速度を差分で求めて照合
import numpy as np
from scipy.integrate import solve_ivp
def p_of(z, R, T0, M, g):
    s = solve_ivp(lambda zz, y: [-y[0]*M*g/(R*T0)], [0, z], [1.0], rtol=1e-12, atol=1e-14)
    return s.y[0, -1]
def H_num(s):
    z = 1e-3*s['R']*s['T_0']/(s['M']*s['g'])
    return -z/np.log(p_of(z, s['R'], s['T_0'], s['M'], s['g']))
def parcel(T0, H, zeta, g=1.0, iso=False, rigid=False):
    p = np.exp(-zeta/H)                    # 等温大気の圧力比
    if rigid: rho_b = 1.0
    else:
        Tp = T0 if iso else T0*p**(2/7)    # 断熱：T ∝ p^(2/7)
        rho_b = p/Tp*T0                    # ρ ∝ p/T（z=0 の空気を1）
    rho_a = p                              # まわり：温度 T0
    return g*(rho_a - rho_b)/rho_b, (T0 if iso else T0*p**(2/7))
eps = 1e-6
def T_lin(s):   # 1次の係数を取り出して ζ をかける
    return s['T_0'] + (parcel(s['T_0'], s['H'], eps*s['H'])[1] - s['T_0'])/(eps*s['H'])*s['ζ']
def a_lin(s, **kw):
    return parcel(1.0, s['H'], eps*s['H'], s['g'], **kw)[0]/(eps*s['H'])*s['ζ']
w1 = lambda s: np.sqrt(-a_lin({**s, 'ζ': 1.0}))
w2 = lambda s: np.sqrt(-a_lin({**s, 'ζ': 1.0}, rigid=True))
assert abs(parcel(1.0, 1.0, 1e-3, 1.0, iso=True)[0]) < 1e-15       # (5) 等温の空気塊は力を受けない
vals = [dict(R=1.0, T_0=1.3, M=0.7, g=2.1, H=1.7, ζ=0.4), dict(R=1.0, T_0=0.6, M=1.9, g=0.8, H=0.9, ζ=-0.3)]
per = 2*np.pi/w1({'H': 8.0e3, 'g': 9.8})
print(per)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'H', H_num), ('2', 'T', T_lin), ('3', '加速度', a_lin), ('3', 'ω_1', w1), ('4', 'ω_2', w2), ('4', '周期の比', lambda s: w2(s)/w1(s))],
      vals=vals, tol=1e-5, skip={('4', '周期'): '下で照合'})
check(__file__, [('4', '周期', float(f'{per:.2g}'))], tol=1e-9,
      skip={('1', 'H'): '上', ('2', 'T'): '上', ('3', '加速度'): '上', ('3', 'ω_1'): '上', ('4', 'ω_2'): '上', ('4', '周期の比'): '上'})

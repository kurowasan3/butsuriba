# 飽和蒸気の断熱膨張：第1法則 m c_V dT = -p dV と状態方程式を数値で解いて δT を，飽和蒸気圧の式を数値積分して δT_s を求め照合．
# 条件 L>c_pT は，実際に圧力を少し下げて過飽和になるかを数値で判定して確かめる
import numpy as np
from scipy.integrate import solve_ivp
def adiabatic_T(T, p, dp, R, M, cp):
    m = 1.0; cv = cp - R/M; V = m*R*T/(M*p)
    # 状態 (T, V) を V について積分し，圧力が p+dp になったときの T
    ev = lambda Vv, y: m*R*y[0]/(M*Vv) - (p + dp); ev.terminal = True
    s = solve_ivp(lambda Vv, y: [-(m*R*y[0]/(M*Vv))/(m*cv)], [V, V*10], [T], events=ev, rtol=1e-12, atol=1e-14)
    return s.y_events[0][0][0]
def sat_T(T, p, dp, R, M, L):
    # dp_s/dT = M L p_s/(R T^2) を p について積分（dT/dp = R T^2/(M L p)）
    s = solve_ivp(lambda pp, y: [R*y[0]**2/(M*L*pp)], [p, p + dp], [T], rtol=1e-12, atol=1e-14)
    return s.y[0, -1]
eps = 1e-6
def dT(s):
    T, p, R, M, cp = s['T'], s['p'], s['R'], s['M'], s['c_p']; d = -eps*p
    return (adiabatic_T(T, p, d, R, M, cp) - T)/d*s['δ']*s['p']   # 採点器は δp を δ×p と読む（δ を δp/p の値として渡す）
def dTs(s):
    T, p, R, M, L = s['T'], s['p'], s['R'], s['M'], s['L']; d = -eps*p
    return (sat_T(T, p, d, R, M, L) - T)/d*s['δ']*s['p']   # 採点器は δp を δ×p と読む（δ を δp/p の値として渡す）
vals = [dict(T=1.3, p=2.0, R=1.0, M=0.7, c_p=2.2, L=3.1, δ=-0.01), dict(T=0.8, p=1.1, R=1.0, M=1.6, c_p=1.5, L=0.9, δ=-0.02)]
def drops(T, L, cp, R=8.31, M=0.05):
    p = 1e5; d = -1e-4*p
    return adiabatic_T(T, p, d, R, M, cp) < sat_T(T, p, d, R, M, L)
assert drops(351, 8.5e5, 1.6e3) and not drops(342, 3.4e5, 1.8e3)
assert drops(300, 1.01*1.0e3*300, 1.0e3) and not drops(300, 0.99*1.0e3*300, 1.0e3)    # L=c_pT の前後で切り替わる
e = 8.5e5/(1.6e3*351); h = 3.4e5/(1.8e3*342)
r2 = lambda v: float(f'{v:.2g}')
print(e, h, 88/8.3)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'δT', dT), ('2', 'δT_s', dTs)], vals=vals, tol=1e-4,
      skip={('4', 'エタノール'): '下で照合', ('4', 'ヘキサン'): '下で照合', ('5', '倍率'): '下で照合'})
check(__file__, [('4', 'エタノール', r2(e)), ('4', 'ヘキサン', r2(h)), ('5', '倍率', r2(88/8.3))], tol=1e-9,
      skip={('1', 'δT'): '上で照合', ('2', 'δT_s'): '上で照合'})

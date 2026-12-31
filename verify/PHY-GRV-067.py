# PHY-GRV-067：月の引力と地球の中心の加速度をベクトルのまま厳密に計算し（展開しない），R/d を小さくした極限と比べる
import numpy as np
from scipy.integrate import quad
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def tidal(G, Mm, d, P):              # 地球に対する物体の単位質量あたりの加速度（月の引力−地球の中心の加速度），O 原点，月は (d,0)
    r = np.array([d, 0.0]) - P
    return G*Mm*r/np.linalg.norm(r)**3 - np.array([G*Mm/d**2, 0.0])
def dW(v, P):                         # 読みの変化 = −m×（外向き成分）
    up = P/np.linalg.norm(P); return -v['m']*tidal(v['G'], v['M_m'], v['d'], P) @ up
from mpmath import mp, mpf, sqrt as msqrt
mp.dps = 60                           # 大きな数の引き算になるので多倍長で
def phi(G, Mm, d, P):                 # 上の加速度の位置エネルギー（単位質量）
    G, Mm, d, x, y = map(mpf, (G, Mm, d, P[0], P[1]))
    return -G*Mm/msqrt((d-x)**2+y**2) + G*Mm/d**2*x
def dh(v):
    R = v['R']; g = mpf(v['G'])*v['M']/mpf(R)**2
    return float((phi(v['G'], v['M_m'], v['d'], (0, R)) - phi(v['G'], v['M_m'], v['d'], (R, 0)))/g)
def dh_slope(v):                       # (4) の与えた式を使わず，厳密な接線成分を地表に沿って積分しても同じ
    R = v['R']; g = v['G']*v['M']/R**2
    f = lambda th: tidal(v['G'], v['M_m'], v['d'], R*np.array([np.cos(th), np.sin(th)])) @ np.array([np.sin(th), -np.cos(th)])
    return quad(f, 0, np.pi/2, epsabs=0, epsrel=1e-12)[0]*R/g
V = [dict(m=1.3, G=0.7, M=2.1, M_m=0.4, R=1.0, d=3.0e4), dict(m=0.6, G=1.9, M=5.3, M_m=1.2, R=0.5, d=2.0e4)]
for v in V: assert abs(dh(v)/dh_slope(v)-1) < 1e-6
# 数値：与えた値（d=60R, M=81M_m）で厳密に計算して2桁に
R0 = 6.4e6; num = dict(m=1, G=1, M=81.0, M_m=1.0, R=R0, d=60*R0)
rel = (dW(num, np.array([0, R0])) - dW(num, np.array([R0, 0])))/(num['G']*num['M']/R0**2)
h0 = dh(num)
print('相対差（厳密）', rel, ' Δh（厳密）', h0)
Ms = 3.3e5*81; D = 1.5e11
small = dict(num, R=R0*1e-3)                   # 比は R/d の最低次で比べる（問題の近似の範囲）：R を小さくして厳密計算
tide_ratio = dh(dict(small, M_m=Ms, d=D))/dh(small)
force_ratio = (Ms/D**2)/(num['M_m']/num['d']**2)
check(__file__, [
    ('1', 'ΔW_A', lambda v: dW(v, np.array([v['R'], 0]))), ('1', 'ΔW_B', lambda v: dW(v, np.array([-v['R'], 0]))),
    ('1', 'ΔW_C', lambda v: dW(v, np.array([0, v['R']]))),
    ('2', '相対差', lambda v: (dW(v, np.array([0, v['R']])) - dW(v, np.array([v['R'], 0])))/(v['m']*v['G']*v['M']/v['R']**2)),
    ('2', '相対差の値', float(f'{rel:.1e}')),
    ('4', 'Δh', dh), ('4', 'Δhの値', float(f'{h0:.2g}')),
    ('5', '潮汐の比', float(f'{tide_ratio:.2g}')), ('5', '引力の比', float(f'{force_ratio:.1e}')),
], vals=V, tol=2e-4)

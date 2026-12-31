# 円錐の輪：小部分の力（張力の合力・垂直抗力・摩擦力・鉛直の力）をベクトルで書き，N と f を連立1次方程式で解いて
# |f|<=μN が成り立つ境目を二分法で求める（閉じた式は使わない）
import numpy as np
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def Nf(T, w, al, R=1.0):
    n = np.array([np.cos(al), np.sin(al)])        # 側面に垂直で外向き（水平外向き, 上向き）
    u = np.array([-np.sin(al), np.cos(al)])       # 母線に沿って上る向き
    b = np.array([T/R, w])                        # 必要な力：内向きの張力合力 T/R を打ち消す外向き, 下向きの w を打ち消す上向き
    N, f = np.linalg.solve(np.column_stack([n, u]), b)
    return N, f
def slack(T, w, al, mu, sign):   # sign=+1: 滑り下り（f が上向き最大）, -1: 滑り上がり
    N, f = Nf(T, w, al); return mu*N - sign*f
def Trange(m, g, al, mu, R=1.0):
    w = m*g/(2*np.pi*R)
    lo = brentq(lambda T: slack(T, w, al, mu, +1), 1e-9, 1e6)
    hi = brentq(lambda T: slack(T, w, al, mu, -1), 1e-9, 1e6)
    return lo*R, hi*R
def F12(T, al, mu, R=1.0):
    F1 = brentq(lambda F: slack(T, F/(2*np.pi*R), al, mu, +1), 0, 1e6)
    F2 = brentq(lambda F: slack(T, -F/(2*np.pi*R), al, mu, -1), 0, 1e6)
    return F1, F2
al4 = np.arctan(0.10); F1, F2 = F12(1.0, al4, 0.30); print('ratio', F1/F2)
print('α→0', F12(1.0, 1e-6, 0.3), 2*np.pi*0.3)
sets = [{'m': 0.3, 'g': 9.8, 'α': 0.6, 'μ': 0.2, 'T': 1.7}, {'m': 1.1, 'g': 2.0, 'α': 1.0, 'μ': 0.5, 'T': 0.4}]
sets3 = [{'T': 1.7, 'α': 0.2, 'μ': 0.5}, {'T': 0.4, 'α': 0.1, 'μ': 0.9}]
smooth = lambda s: brentq(lambda T: Nf(T, s['m']*s['g']/(2*np.pi), s['α'])[1], 1e-9, 1e6)
check(__file__, [('1', 'T', smooth), ('2', 'T_min', lambda s: Trange(s['m'], s['g'], s['α'], s['μ'])[0]), ('2', 'T_max', lambda s: Trange(s['m'], s['g'], s['α'], s['μ'])[1]),
                 ('4', 'F_1/F_2', F1/F2), ('5', '極限', lambda s: F12(s['T'], 1e-7, s['μ'])[0])], vals=sets, tol=2e-2,
      skip={('3', 'F_1'): 'μ>tanα の値の組で下で比べる', ('3', 'F_2'): '同左'})
check(__file__, [('3', 'F_1', lambda s: F12(s['T'], s['α'], s['μ'])[0]), ('3', 'F_2', lambda s: F12(s['T'], s['α'], s['μ'])[1])], vals=sets3, tol=1e-6,
      skip={('1', 'T'): '上で比べた', ('2', 'T_min'): '上で比べた', ('2', 'T_max'): '上で比べた', ('4', 'F_1/F_2'): '上で比べた', ('5', '極限'): '上で比べた'})

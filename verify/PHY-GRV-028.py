# PHY-GRV-028：食連星．真の質量・半径から観測量（周期・視線速度の振幅・食の接触時刻）を円運動の厳密な射影で作り，
# 登録した式に観測量を入れて真の値が戻るかを比べる（直線運動の近似の誤差は (R/a)^2 程度なので R/a を小さくとる）
import sys, pathlib, math
import numpy as np
from scipy.optimize import brentq
def observe(G, MA, MB, RA, RB, a):
    P = 2*math.pi*math.sqrt(a**3/(G*(MA+MB)))
    w = 2*math.pi/P
    vA, vB = w*a*MB/(MA+MB), w*a*MA/(MA+MB)
    # 地球方向を y とすると，B の A に対する射影位置は x(t)=a sin(wt)（t=0 で B が A の真正面）
    x = lambda t: a*math.sin(w*t)
    t1 = brentq(lambda t: x(t) + (RA+RB), -P/4, 0)
    t2 = brentq(lambda t: x(t) + (RA-RB), -P/4, 0)
    t3 = brentq(lambda t: x(t) - (RA-RB), 0, P/4)
    return dict(P=P, v_A=vA, v_B=vB, t_1=t1, t_2=t2, t_3=t3)
truth = [dict(G=1.3, MA=2.0, MB=0.9, RA=2e-3, RB=7e-4, a=1.7), dict(G=0.7, MA=5.0, MB=4.1, RA=1.1e-3, RB=3e-4, a=2.4)]
vals = []
for s_ in truth:
    o = observe(**s_); o.update(G=s_['G'], R_A=s_['RA'], R_B=s_['RB'], a=s_['a'], TMA=s_['MA'], TMB=s_['MB']); vals.append(o)
# (4) 数値：与えた観測量から直接
P_, v_ = 6.28e5, 2.0e5
a4 = v_*P_/(2*3.14); Msum = v_**2*a4/6.7e-11
MA4, MB4, RA4 = Msum*150/200, Msum*50/200, v_*2.0e4/2
# (5) 傾き：視線速度は cosα 倍，食の条件 a sinα < RA+RB，最小の比
alpha_max = math.asin(3.0e9/a4); ratio5 = float(f'{math.cos(alpha_max)**3:.2g}')
# 傾いた軌道で振幅を cosα 倍にすると (2) の式の値が cos^3 α 倍になること（数値）
al = 0.1; o = observe(**truth[0]); est = (o['v_A']+o['v_B'])**3*math.cos(al)**3*o['P']/(2*math.pi*truth[0]['G'])
assert abs(est/(truth[0]['MA']+truth[0]['MB']) - math.cos(al)**3) < 1e-9
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'M_A/M_B', lambda v: v['TMA']/v['TMB']),
                 ('2', 'a', lambda v: v['a']), ('2', 'M_A+M_B', lambda v: v['TMA']+v['TMB']),
                 ('3', 'R_B', lambda v: v['R_B']), ('3', 'R_A', lambda v: v['R_A']),
                 ('5', 'sinα の上限', lambda v: (v['R_A']+v['R_B'])/v['a']), ('5', '何倍以上', ratio5)], vals=vals, tol=1e-5,
      skip={('4', 'M_A'): '数値の小問は下の2回目の照合で比べる', ('4', 'M_B'): '同上', ('4', 'R_A'): '同上'})
check(__file__, [('1', 'M_A/M_B', 3.0), ('2', 'a', a4), ('2', 'M_A+M_B', Msum), ('3', 'R_B', v_*1.0e4/2), ('3', 'R_A', RA4),
                 ('4', 'M_A', float(f'{MA4:.2g}')), ('4', 'M_B', float(f'{MB4:.2g}')), ('4', 'R_A', float(f'{RA4:.2g}')),
                 ('5', 'sinα の上限', 0.15), ('5', '何倍以上', ratio5)],
      vals=[dict(P=P_, v_A=5.0e4, v_B=1.5e5, t_1=0.0, t_2=1.0e4, t_3=2.0e4, G=6.7e-11*3.14/math.pi, R_A=2.0e9, R_B=1.0e9, a=a4)], tol=1e-3)

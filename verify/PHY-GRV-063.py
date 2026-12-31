# PHY-GRV-063：近似を使わずに各星のエネルギーを厳密に計算し，M/m を大きくした極限と登録した答えを比べる
import numpy as np
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from mpmath import mp, mpf, sqrt as msqrt, findroot
mp.dps = 50

def exact(G, M, m, a, sense=+1):
    G, M, m, a = map(mpf, (G, M, m, a))
    rt = findroot(lambda r: G*M/(r-a/2)**2 - G*M/(r+a/2)**2 - 2*G*m/a**2, a*(M/m)**(mpf(1)/3))   # 厳密な潮汐の条件
    vp = msqrt(2*G*M/rt); u = msqrt(G*m/(2*a))
    eA = (vp+sense*u)**2/2 - G*M/(rt+a/2)        # A：遠い側
    eB = (vp-sense*u)**2/2 - G*M/(rt-a/2)
    return rt, vp, u, eA, eB

def F(key):
    def f(v):
        rt, vp, u, eA, eB = exact(v['G'], v['M'], v['m'], v['a'])
        _, _, _, eA2, eB2 = exact(v['G'], v['M'], v['m'], v['a'], -1)
        G, M, m, a = map(mpf, (v['G'], v['M'], v['m'], v['a']))
        if key == 'dacc':                       # 加速度の差（距離 r での厳密値）
            r = mpf(v['r']); return float(G*M/(r-a/2)**2 - G*M/(r+a/2)**2)
        if key == 'rt': return float(rt)
        if key == 'vp': return float(vp)
        if key == 'u': return float(u)
        if key == 'ratio': return float(u/vp)
        if key == 'vinf': assert eA > 0 and eB < 0; return float(msqrt(2*eA))
        if key == 'ac': return float(G*M/(2*abs(eB)))
        if key == 'Tc': ac = G*M/(2*abs(eB)); return float(2*mp.pi*msqrt(ac**3/(G*M))/(2*mp.pi*msqrt(a**3/(2*G*m))))
        if key == 'ret': assert eA2 < 0 and eB2 > 0; return float(msqrt(eB2/eA))
    return f

# M/m を十分大きくして，次の次数の補正 (m/M)^(1/3) を小さくする
V = [dict(G=1.3, M=2.0e15, m=0.7, a=0.9, r=4.1e5), dict(G=0.6, M=5.0e14, m=1.9, a=1.6, r=2.3e5)]
# 数値：与えた値で厳密に計算し 2 桁に丸める
_, _, _, eAv, _ = exact(6.7e-11, 3.0e36, 3.0e30, 2.0e10)
vnum = float(f'{float(msqrt(2*eAv)):.1e}')
print('v_inf (exact, given numbers) =', float(msqrt(2*eAv)))
check(__file__, [
    ('1', '加速度の差', F('dacc')), ('1', 'r_t', F('rt')),
    ('2', 'v_p', F('vp')), ('2', 'u', F('u')), ('2', 'u/v_p', F('ratio')),
    ('3', 'v_∞', F('vinf')), ('3', 'v_∞の値', vnum),
    ('4', 'a_c', F('ac')), ('4', 'T_c/T_b', F('Tc')),
    ('5', '倍率', F('ret')),
], vals=V, tol=3e-4)   # (5) の逃げ出す星（B）は F('ret') の assert で確認

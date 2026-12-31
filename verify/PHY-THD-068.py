# 溶解平衡とピストン：物質量の保存を数値で解き，仕事 ∫p dV_G を数値積分して照合
import numpy as np, sympy as sp
from scipy.integrate import quad
pa, m, g, S, h1, R, T1, T2, k1, k2, VL, nT, p0, p1 = sp.symbols('p_a m g S h_1 R T_1 T_2 k_1 k_2 V_L n_T p_0 p_1', positive=True)
def nT_num(s):
    P0 = float(s[pa] + s[m]*s[g]/s[S])
    return P0*float(s[S]*s[h1])/float(s[R]*s[T1]) + float(s[k1])*P0*float(s[VL])
def h2_num(s):
    P0 = float(s[pa] + s[m]*s[g]/s[S]); N = nT_num(s)
    ng = N - float(s[k2])*P0*float(s[VL])
    return ng*float(s[R]*s[T2])/(P0*float(s[S]))
def W_num(s):
    N, Rv, T, P0, P1, kv, V = (float(s[x]) for x in (nT, R, T2, p0, p1, k2, VL))
    VG = lambda p: (N - kv*p*V)*Rv*T/p
    dVG = lambda p: (VG(p*(1 + 1e-7)) - VG(p*(1 - 1e-7)))/(2e-7*p)
    return quad(lambda p: p*dVG(p), P0, P1)[0]   # ∫ p (dV_G/dp) dp
vals = [{pa: 1.1, m: 0.7, g: 1.3, S: 0.9, h1: 1.4, R: 0.8, T1: 1.2, T2: 1.9, k1: 0.5, k2: 0.3, VL: 0.6, nT: 2.0, p0: 1.7, p1: 0.4},
        {pa: 2.3, m: 0.2, g: 2.0, S: 1.6, h1: 0.5, R: 1.7, T1: 0.9, T2: 1.1, k1: 1.2, k2: 0.2, VL: 1.3, nT: 0.7, p0: 3.0, p1: 1.1}]
# (2)(3) 数値
ng1, nd1 = 0.020, 0.080; nd2 = nd1*0.60; ng2 = ng1 + nd1 - nd2
mol_ratio = ng2/ng1; h_ratio = ng2*308/(ng1*280); Wratio = (ng1 + nd1)/ng2
print(mol_ratio, h_ratio, Wratio)
hid = lambda s: float(s[k2]*s[p0]*s[VL])*float(s[R]*s[T2])/float(s[p0])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'n_T', nT_num), ('2', 'h_2', h2_num), ('2', '物質量の倍率', mol_ratio), ('2', '高さの倍率', h_ratio),
                 ('3', 'W', W_num), ('3', '倍率', Wratio), ('4', '見かけの体積', hid)], vals=vals, tol=1e-6)

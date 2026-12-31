# PHY-PHO-020：連星の白色矮星の重力赤方偏移（波長の範囲 → 公転の速さ・質量・半径）
import sympy as sp, numpy as np
G_, c_ = 6.67e-11, 3.0e8
lam0 = 600.000
A = (599.958, 599.982); B = (600.006, 600.054); T_ = 3.0e8; RA = 6.0e8

# (1) 光子のエネルギー保存を厳密に（質量 E/c^2 が位置エネルギー -GMm/R をもつ）→ 1次の係数
G, M, R, c, h, f = sp.symbols('G M R c h f', positive=True)
fprime = f*(1-G*M/(R*c**2))
z_exact = f/fprime-1
z1 = sp.series(z_exact.subs(G, sp.Symbol('x')*G), sp.Symbol('x'), 0, 2).removeO().subs(sp.Symbol('x'), 1)

# (2) 観測の模型を作って当てはめる：λ = λ0(1+V/c+u/c+z)（1次），u = K sin φ
def fit(rng):
    lo, hi = rng
    return c_*(hi-lo)/2/lam0, (hi+lo)/2
KA, cA = fit(A); KB, cB = fit(B)
zB = (cB-cA)/lam0
# (3) 2体の円運動を運動方程式から数値で解く：未知 MA, MB
MA, MB = sp.symbols('M_A M_B', positive=True)
rA, rB = KA*T_/(2*np.pi), KB*T_/(2*np.pi); a = rA+rB
S30 = 1e30   # 質量を 10^30 kg 単位にして解く
sol = sp.nsolve([(MA*KA**2/rA-G_*S30*MA*MB/a**2)/KA**2*rA, (MB*KB**2/rB-G_*S30*MA*MB/a**2)/KB**2*rB], [MA, MB], [2, 1])
MAv, MBv = float(sol[0])*S30, float(sol[1])*S30
RB = G_*MBv/(c_**2*zB)
zA = G_*MAv/(RA*c_**2)
RB_true = G_*MBv/(c_**2*(zB+zA))
print(f'K_A={KA:.4g} K_B={KB:.4g} z_B={zB:.4g} M_A={MAv:.4g} M_B={MBv:.4g} R_B={RB:.4g} z_A={zA:.4g} ずれ={(RB/RB_true-1)*100:.2f}%')
assert 2.5 < (RB/RB_true-1)*100 < 4.0           # 約3％大きい

KAs, KBs, Ts, Gs = sp.symbols('K_A K_B T G', positive=True)
mb_sym = sp.solve([sp.Symbol('mA')*KAs**2/(KAs*Ts/(2*sp.pi))-Gs*sp.Symbol('mA')*sp.Symbol('mB')/((KAs+KBs)*Ts/(2*sp.pi))**2], [sp.Symbol('mB')], dict=True)[0][sp.Symbol('mB')]

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets = [{G: 1.3, M: 2.2, R: 0.7, c: 3.1, KAs: 0.8, KBs: 1.7, Ts: 2.3}, {G: 0.4, M: 1.1, R: 1.9, c: 1.4, KAs: 2.1, KBs: 0.6, Ts: 0.9}]
check(__file__, [('1', 'z', z1), ('3', 'M_B', mb_sym)], vals=sets,
      skip={(p, k): '下で数値として照合' for p, k in [('2', 'K_A'), ('2', 'K_B'), ('2', 'z_B'), ('3', 'M_Bの値'), ('4', 'R_B'), ('5', 'z_A')]})
check(__file__, [('2', 'K_A', KA), ('2', 'K_B', KB), ('2', 'z_B', zB), ('3', 'M_Bの値', MBv), ('4', 'R_B', RB), ('5', 'z_A', zA)], vals={}, tol=4e-2,
      skip={('1', 'z'): '上で照合', ('3', 'M_B'): '上で照合'})

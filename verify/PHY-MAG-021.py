# n型半導体のホール素子：電子にはたらく力のつり合いをベクトルで解き，数値の小問は連立方程式で求める
import numpy as np, sympy as sp
I,B,n,e,b,d=sp.symbols('I B n e b d',positive=True)
v=sp.symbols('v',positive=True); vs=sp.solve(sp.Eq(n*e*v*b*d,I),v)[0]
# 電子（電荷 -e）の速度 -v x̂，磁場 B ẑ。ホール電場 E ŷ とのつり合い：(-e)(E ŷ + (-v x̂)×(B ẑ)) = 0
Ey=sp.symbols('E_y'); F=(-e)*(sp.Matrix([0,Ey,0])+sp.Matrix([-vs,0,0]).cross(sp.Matrix([0,0,B])))
EH=sp.solve(F[1],Ey)[0]; VPQ=sp.simplify(-EH*b)            # V_P - V_Q = -∫_Q^P E dy = -E_y b
print('E_y =',EH,'  V_P-V_Q =',VPQ)                        # 負の E_y（-y 向き）→ P が高い
assert sp.simplify(VPQ)==sp.simplify(I*B/(n*e*d))
# 正孔なら符号が逆
Fh=e*(sp.Matrix([0,Ey,0])+sp.Matrix([vs,0,0]).cross(sp.Matrix([0,0,B]))); assert sp.simplify(-sp.solve(Fh[1],Ey)[0]*b)==-VPQ
# (2)
en=1.6e-19; nn=float(sp.solve(sp.Eq(VPQ.subs({I:sp.Rational(4,1000),B:sp.Rational(1,10),e:sp.Rational(16,10)*sp.Integer(10)**-19,d:sp.Rational(2,10000)}),sp.Rational(125,10000)),n)[0])
# (3)
K=float((VPQ/B).subs({I:4.0e-3,n:nn,e:en,d:0.20e-3}))
Bw,B0=sp.symbols('B_w B_0'); s=sp.solve([K*(B0+Bw)-15.0e-6,K*(B0-Bw)+10.0e-6],[Bw,B0])
mu0=4e-7*np.pi; Iw=float(s[Bw])*2*np.pi*2.0e-2/mu0
# (4)
ratio=float((VPQ.subs(n,8.0e28)/VPQ.subs(n,nn)))
print('n=%.4g K=%.6g Bw=%.4g B0=%.4g Iw=%.6g ratio=%.4g'%(nn,K,s[Bw],s[B0],Iw,ratio))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','v',vs),('1','V_H',VPQ),('2','n',nn),('3','K',K),('3','B_w',float(s[Bw])),('3','B_0',float(s[B0])),('3','I_w',Iw),('4','倍率',ratio)],
      vals=[{I:0.7,B:1.3,n:2.1,e:0.9,b:1.7,d:0.4},{I:3.1,B:0.2,n:0.6,e:1.4,b:0.8,d:2.2}], tol=1e-9)

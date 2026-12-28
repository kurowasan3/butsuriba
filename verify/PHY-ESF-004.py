import sympy as sp
k,Q,a,b,c,r=sp.symbols('k Q a b c r',positive=True)
q=sp.symbols('q')
# potentials of thin shells: sum of k q_i / max(r,R_i)
def V(rr,qA,qB,qC):
    return sum(k*qi/sp.Max(rr,Ri) for qi,Ri in [(qA,a),(qB,b),(qC,c)])
# A charge q, B charge Q, C charge -q (A+C neutral)
VA=k*q/a+k*Q/b+k*(-q)/c; VC=k*q/c+k*Q/c-k*q/c
qs=sp.solve(sp.Eq(VA,VC),q)[0]; print('q_A=',sp.factor(qs))
VB=k*qs/b+k*Q/b-k*qs/c
dV=sp.simplify(VB-VA.subs(q,qs)); print('V_B-V_A=',sp.factor(dV))
Ceff=sp.simplify(Q/dV); print('C_eff=',sp.factor(Ceff))
print('parallel check:',sp.simplify(Ceff-(a*b/(k*(b-a))+b*c/(k*(c-b)))))
# surface charges of B: inner -q_A, outer Q+q_A ; C inner -(Q+q_A), outer Q
print('B inner',sp.factor(-qs),' B outer',sp.factor(Q+qs))
# grounding C: A and C potential 0. A charge q', C charge qC', B Q
q1,qC=sp.symbols('q1 qC')
s=sp.solve([sp.Eq(k*q1/a+k*Q/b+k*qC/c,0),sp.Eq(k*(q1+Q+qC)/c,0)],[q1,qC])
print('after grounding qA',sp.factor(s[q1]),' qC',sp.factor(s[qC]),' flow from C to ground', sp.factor(-q*0+(-qs)-s[qC]))
# energies 1/2 sum q V
U1=sp.Rational(1,2)*(qs*VA.subs(q,qs)+Q*VB+(-qs)*VC.subs(q,qs))
VA2=0; VB2=k*s[q1]/b+k*Q/b+k*s[qC]/c
U2=sp.Rational(1,2)*(Q*VB2)
print('U1-U2=',sp.factor(sp.simplify(U1-U2)))
# field energy outside c
print('outside field energy', sp.integrate(sp.Rational(1,2)*(1/(4*sp.pi*k))*(k*Q/r**2)**2*4*sp.pi*r**2,(r,c,sp.oo)))
# numeric example a=1,b=2,c=4
print('numeric q_A/Q',qs.subs({a:1,b:2,c:4,Q:1}))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
import numpy as np
from scipy.integrate import quad
_vals=[{k:1.3,Q:.7,a:.6,b:1.1,c:1.9,r:2.7}, {k:.8,Q:2.1,a:.35,b:1.7,c:2.05,r:3.3}]
def _shell(R_,x):                        # 半径 R_ の球殻（電気量1, k=1）の電位：輪に分けた和
    return quad(lambda u: .5/np.sqrt(R_*R_+x*x-2*R_*x*u),-1,1)[0]
def _state(v,ground):                    # 未知：A, C の電気量。条件：A と C が等電位、（和が 0 または V_C=0）
    R_=[v[a],v[b],v[c]]; P=np.array([[v[k]*_shell(max(i,j),min(i,j)*(1-1e-12)) for j in R_] for i in R_])
    M=[[P[0,0]-P[2,0],P[0,2]-P[2,2]],[1,1] if not ground else [P[2,0],P[2,2]]]
    qa,qc=np.linalg.solve(M,[-(P[0,1]-P[2,1])*v[Q],0 if not ground else -P[2,1]*v[Q]])
    q_=np.array([qa,v[Q],qc]); V_=P@q_; return q_,V_,.5*q_@V_
_enc=lambda v,x: sum(qi for qi,Ri in zip(_state(v,0)[0],(v[a],v[b],v[c])) if Ri<x)     # 半径 x の球面の内側の電気量
_E=lambda v,x: v[k]*_enc(v,x)/x**2                                                      # ガウスの法則（外向き正）
def _surf(v):                            # 導体内部の電場 0 → 内側の面の電気量 = −(内側の全電気量)
    q_=_state(v,0)[0]; Bi=-q_[0]; Ci=-(q_[0]+q_[1]); return Bi,q_[1]-Bi,Ci,q_[2]-Ci
check(__file__, [('1','q_A',lambda v:_state(v,0)[0][0]), ('2','C外側',lambda v:_surf(v)[3]), ('3',1,lambda v:_E(v,.5*v[a])),
                 ('3',2,lambda v:_E(v,v[r])), ('4','電気容量',lambda v:v[Q]/(_state(v,0)[1][1]-_state(v,0)[1][0])),
                 ('5',1,lambda v:-_state(v,1)[0][[0,2]].sum()), ('5',2,lambda v:_state(v,0)[2]-_state(v,1)[2])], vals=_vals)
_ab,_bc=lambda v:.37*v[a]+.63*v[b],lambda v:.44*v[b]+.56*v[c]          # 各領域の中の点
_tex=[('2 B内',lambda v:_surf(v)[0],a*(c-b)/(b*(c-a))*Q), ('2 B外',lambda v:_surf(v)[1],c*(b-a)/(b*(c-a))*Q),
      ('2 C内',lambda v:_surf(v)[2],-c*(b-a)/(b*(c-a))*Q),
      ('3 a<r<b 内向き',lambda v:-_E(v,_ab(v)),k*a*(c-b)*Q/(b*(c-a)*(sp.Float(.37)*a+sp.Float(.63)*b)**2)),
      ('3 b<r<c 外向き',lambda v:_E(v,_bc(v)),k*c*(b-a)*Q/(b*(c-a)*(sp.Float(.44)*b+sp.Float(.56)*c)**2))]
for _n,_a,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(_f.subs(_v),_a(_v)), _n
for _v in _vals:
    _g=np.linspace(.01,3*_v[c],3000); _q=_state(_v,0)[0]
    _p=sum(_v[k]*qi/np.maximum(_g,Ri) for qi,Ri in zip(_q,(_v[a],_v[b],_v[c]))); assert abs(_g[_p.argmax()]-_v[b])<=_g[1]-_g[0]  # 電位が最も高いのは B
    assert np.allclose(_state(_v,1)[0][0],_q[0]) and _q[0]<0 and _state(_v,1)[0][[0,2]].sum()<0     # 内部の配置は不変、正電荷が C から大地へ
    # 接地線を流れる間のジュール熱 = ∫(C の電位)dq：途中（まだ x だけ逃げた）の C の電位から
    assert _ok(quad(lambda x:_v[k]*(_v[Q]-x)/_v[c],0,_v[Q])[0],_state(_v,0)[2]-_state(_v,1)[2])

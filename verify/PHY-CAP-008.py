# N24-1 verification: capacitor network with two batteries, energy bookkeeping
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
C,E=sp.symbols('C E',positive=True)
x=sp.symbols('x')
# Step1: S1 closed (P=3E), Q node isolated (charge 0)
VQ1=sp.solve(C*(x-3*E)+2*C*x,x)[0]; print('VQ1',VQ1)
Qa1=C*(3*E-VQ1); Qb1=2*C*VQ1; U1=sp.Rational(1,2)*C*(3*E-VQ1)**2+sp.Rational(1,2)*2*C*VQ1**2
print('Qa1,Qb1,U1',Qa1,Qb1,U1)
# Procedure A: S1,S2 closed: P=3E, Q=2E
Qa2=C*(3*E-2*E); Qb2=2*C*2*E; U2=sp.Rational(1,2)*C*E**2+sp.Rational(1,2)*2*C*(2*E)**2
qS2=(-Qa2+Qb2)-(-Qa1+Qb1); qS1=Qa2-Qa1
W2=2*E*qS2; W1=3*E*qS1; H=W1+W2-(U2-U1)
print('A: qS2',qS2,'W1',W1,'W2',W2,'dU',U2-U1,'H',sp.simplify(H))
# then open S1,S2, close S3 (P=0), Q isolated charge -Qa2+Qb2
qQ=-Qa2+Qb2
VQ3=sp.solve(C*(x-0)+2*C*x-qQ,x)[0]; U3=sp.Rational(1,2)*C*VQ3**2+sp.Rational(1,2)*2*C*VQ3**2
print('VQ3',VQ3,'H3',sp.simplify(U2-U3),'charge through S3',(C*(0-VQ3))-Qa2)
# Procedure B: from step1 open S1 (P isolated, plate charge Qa1), close S2 (Q=2E)
VP=sp.solve(C*(x-2*E)-Qa1,x)[0]
QbB=2*C*2*E; QaB=C*(VP-2*E); qS2B=(-QaB+QbB)-(-Qa1+Qb1)
UB=sp.Rational(1,2)*C*(VP-2*E)**2+sp.Rational(1,2)*2*C*(2*E)**2
HB=2*E*qS2B-(UB-U1); print('B: VP',VP,'qS2',qS2B,'H',sp.simplify(HB))
# numerical ODE check of procedure A heat (C=1,E=1,R1=1,R2=2.3)
Cn,En,R1,R2,R3=1.0,1.0,1.0,2.3,0.7
def rhsA(t,y):
    VP,VQ,h=y  # node voltages; charges: Ca=C(VP-VQ), Cb=2C VQ
    i1=(3*En-VP)/R1; i2=(2*En-VQ)/R2
    # node P: i1 = C d(VP-VQ)/dt ; node Q: i2 + C d(VP-VQ)/dt = 2C dVQ/dt
    dVQ=(i2+i1)/(2*Cn); dVP=i1/Cn+dVQ
    return [dVP,dVQ,R1*i1**2+R2*i2**2]
s=solve_ivp(rhsA,[0,80],[3*En*2/3*0+3*En- (1.0),1.0,0],rtol=1e-10,atol=1e-12)
# initial: VQ1=E, VP=3E
s=solve_ivp(rhsA,[0,80],[3.0,1.0,0],rtol=1e-10,atol=1e-12)
print('numeric A heat',s.y[2,-1],'final',s.y[0,-1],s.y[1,-1])
def rhs3(t,y):
    VP,VQ,h=y  # S3: P to ground via R3, Q isolated: charge conservation
    i3=-VP/R3  # current into P from ground
    # Q isolated: C(VQ-VP)+2C VQ const -> 3dVQ = dVP
    # node P: i3 = C d(VP-VQ)/dt = C(dVP - dVP/3) = (2/3)C dVP
    dVP=i3/(2/3*Cn); dVQ=dVP/3
    return [dVP,dVQ,R3*i3**2]
s3=solve_ivp(rhs3,[0,80],[3.0,2.0,0],rtol=1e-10,atol=1e-12)
print('numeric S3 heat',s3.y[2,-1],'VQ',s3.y[1,-1])
def rhsB(t,y):
    VP,VQ,h=y  # P isolated: d(VP-VQ)=0
    i2=(2*En-VQ)/R2; dVQ=i2/(2*Cn); return [dVQ,dVQ,R2*i2**2]
sB=solve_ivp(rhsB,[0,80],[3.0,1.0,0],rtol=1e-10,atol=1e-12)
print('numeric B heat',sB.y[2,-1],'VP',sB.y[0,-1])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
# 回路の微分方程式を、帯電なしの状態から操作の順に1回ずつ積分する（電池の仕事と抵抗の熱は別々に積分）
def _run(ops,c,e,Rs):
    # y=[qa（C の P 側）, qb（2C の Q 側）]。抵抗の電流は P・Q に入る向きを正。戻り値は各操作の [電位P, 電位Q, U, S1〜S3 の電気量, 熱1〜3]
    y=np.zeros(2); out=[]
    def pot(y): vq=y[1]/(2*c); return vq+y[0]/c, vq
    def cur(y,on):
        vp,vq=pot(y); return np.array([on[0]*(3*e-vp)/Rs[0], on[1]*(2*e-vq)/Rs[1], on[2]*(0-vp)/Rs[2]])
    for on in ops:
        def f(t,z):
            i=cur(z[:2],on); dqa=i[0]+i[2]; return [dqa, dqa+i[1], *i, *(np.array(Rs)*i**2)]
        z=solve_ivp(f,[0,60*c*max(Rs)],[*y,0,0,0,0,0,0],method='LSODA',rtol=1e-11,atol=1e-13).y[:,-1]
        y=z[:2]; vp,vq=pot(y); out.append([vp,vq,y[0]**2/(2*c)+y[1]**2/(4*c),*z[2:]])
    return out
_vals=[{C:1.3,E:2.7},{C:.45,E:1.9}]
for _s in _vals:
    _c,_e=_s[C],_s[E]
    for _R in [(1,2.3,.7),(3.1,.4,1.7)]:                      # 抵抗値によらないこと
        _I,_II,_III=_run([(1,0,0),(1,1,0),(0,0,1)],_c,_e,_R); _,_B=_run([(1,0,0),(0,1,0)],_c,_e,_R)
        _num=[('1 Q の電位',_I[1],VQ1),('1 電気量',_II[4],qS2),('2 W1',3*_e*_II[3],W1),('2 W2',2*_e*_II[4],W2),('3 HA',sum(_II[6:]),H),
              ('4 Q の電位',_III[1],VQ3),('4 熱',_III[8],U2-U3),('5 P の電位',_B[0],VP),('5 HB',_B[7],HB)]
        for _n,_a,_b in _num: assert _ok(_a,sp.sympify(_b).subs(_s),1e-6),(_n,_a,_b)
        assert _II[4]>0 and _II[3]<0 and _B[6]==0               # S2 は Q へ向かう向き、電池 3E は充電される。(5) で R1 は発熱しない
        assert _ok(3*_e*_II[3]+2*_e*_II[4], _II[2]-_I[2]+sum(_II[6:])) and _ok(_II[2]-_III[2],_III[8]) and _ok(2*_e*_B[4],_B[2]-_I[2]+_B[7])   # 収支
        assert sum(_II[6:])>_B[7]
check(__file__, [('1','Q の電位',VQ1),('1','電気量の大きさ',qS2),('2','W_1',W1),('2','W_2',W2),('3','H_A',H),
                 ('4','Q の電位',VQ3),('4','ジュール熱',U2-U3),('5','P の電位',VP),('5','H_B',HB)], vals=_vals)

# 棒でつないだ2球：棒の力を拘束条件から毎時刻求めて（S = (F e_x/m + |v_rel|^2/L)/(1/m+1/M)），2球の運動方程式を数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
F,L,m,M=sp.symbols('F L m M',positive=True)
def rhs(Fn,Ln,mn,Mn):
    def f(t,Y):
        rA,rB,vA,vB=Y[0:2],Y[2:4],Y[4:6],Y[6:8]
        d=rA-rB; e=d/np.linalg.norm(d); vr=vA-vB
        S=(Fn*e[0]/mn+vr@vr/np.linalg.norm(d))/(1/mn+1/Mn)        # 棒の張力（A を B へ引く向きを正）
        aA=(np.array([Fn,0])-S*e)/mn; aB=S*e/Mn
        return [*vA,*vB,*aA,*aB]
    return f
def run(Fn,Ln,mn,Mn,T):
    ev=lambda t,Y:(Y[1]-Y[3]) if t>1e-9 else -1.0; ev.terminal=True; ev.direction=1   # 棒が x 軸に平行（A と B の y が等しい）
    return solve_ivp(rhs(Fn,Ln,mn,Mn),[0,T],[0,0,0,Ln,0,0,0,0],events=ev,rtol=1e-12,atol=1e-14,dense_output=True)
vals=[{F:1.3,L:0.9,m:0.7,M:1.1},{F:2.2,L:1.6,m:1.8,M:0.5}]
R=[]
for s in vals:
    Fn,Ln,mn,Mn=s[F],s[L],s[m],s[M]
    so=run(Fn,Ln,mn,Mn,100*np.sqrt(mn*Ln/Fn)); t1=so.t_events[0][0]; Y=so.y_events[0][0]
    assert Y[0]>Y[2]                                   # B が A の後ろ
    d0=rhs(Fn,Ln,mn,Mn)(0,np.array([0,0,0,Ln,0,0,0,0.0]))
    aA0,aB0=np.hypot(*d0[4:6]),np.hypot(*d0[6:8])
    XG=(mn*Y[0]+Mn*Y[2])/(mn+Mn); VG=(mn*Y[4:6]+Mn*Y[6:8])/(mn+Mn)
    Kr=0.5*mn*np.sum((Y[4:6]-VG)**2)+0.5*Mn*np.sum((Y[6:8]-VG)**2)
    om=abs(Y[5]-Y[7])/Ln
    rA,rB,vA,vB=Y[0:2],Y[2:4],Y[4:6],Y[6:8]; e=(rA-rB)/Ln; S=(Fn*e[0]/mn+(vA-vB)@(vA-vB)/Ln)/(1/mn+1/Mn)
    # その後の最大の傾き：もう少し積分して棒と x 軸のなす角の最大値
    s2=solve_ivp(rhs(Fn,Ln,mn,Mn),[t1,t1+4*t1],Y,rtol=1e-12,atol=1e-14,max_step=t1/500)
    ang=np.degrees(np.abs(np.arctan2(s2.y[1]-s2.y[3],s2.y[0]-s2.y[2]))).max()
    assert abs(ang-90)<1e-3
    e0=np.array([0,-1.0]); S0=(Fn*e0[0]/mn+0.0)/(1/mn+1/Mn)
    R.append(dict(aA=aA0,aB=aB0,S0=abs(S0),dif=Y[0]-XG,K=Kr,om=om,vBy=abs(Y[7]),S=S,ang=ang))
    print({k:round(float(v),8) for k,v in R[-1].items()})
# (5) の境目：3MF/(m+M) = F
Mc=sp.solve(sp.Eq(3*M*F/(m+M),F),M)[0]; assert sp.simplify(Mc-m/2)==0
at=lambda k:(lambda s: R[vals.index(s)][k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','a_A',at('aA')),('1','a_B',at('aB')),('1','棒の力',at('S0')),('2','差',at('dif')),('2','K',at('K')),('3','ω',at('om')),
                 ('3','Bの速度のy成分の大きさ',at('vBy')),('4','棒の力の大きさ',at('S')),('5','最大の角',90.0)], vals=vals, tol=2e-6)

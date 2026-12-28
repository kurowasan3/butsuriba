# N61-1 spectroscopic binary with systemic velocity, unequal masses
import numpy as np, sympy as sp
G=6.67e-11; c=3.0e8; Ry=1.10e7
lam0=16/(3*Ry)   # H-beta: 1/lam = R(1/4-1/16)
print('lam0 =',lam0)
# choose truth
M1,M2=3.0e30,1.5e30; a=2.0e10; V=2.0e4
T=2*np.pi*np.sqrt(a**3/(G*(M1+M2))); w=2*np.pi/T
a1=a*M2/(M1+M2); a2=a*M1/(M1+M2); v1=w*a1; v2=w*a2
t=np.linspace(0,T,400001)
# star1 at angle wt, star2 opposite; observer along +x far away (receding = +x). radial vel = x-velocity
vr1=V+(-v1*np.sin(w*t)); vr2=V+(v2*np.sin(w*t))
l1=lam0*(1+vr1/c); l2=lam0*(1+vr2/c)   # moving source, observer at rest
sep=np.abs(l1-l2)
merge=t[np.where(np.diff(np.sign(l1-l2))!=0)[0]]; print('merge times',merge[:3],'T',T)
tau=merge[1]-merge[0] if merge[0]>1 else merge[1]
lamA=lam0*(1+V/c); i=np.argmax(sep); lB=min(l1[i],l2[i]); lC=max(l1[i],l2[i])
# inversion formulas
Tm=2*tau; Vm=c*(lamA-lam0)/lam0; vB=c*(lamA-lB)/lam0; vC=c*(lC-lamA)/lam0
MB=vC*(vB+vC)**2*Tm/(2*np.pi*G); MC=vB*(vB+vC)**2*Tm/(2*np.pi*G)
print('T',Tm,T,' V',Vm,V,' vB vC',vB,vC,'(true',v1,v2,')')
print('MB MC',MB,MC,' true',M1,M2, ' separation', (vB+vC)*Tm/(2*np.pi), a)
# symbolic check of mass formula
vb,vc,TT,GG=sp.symbols('v_B v_C T G',positive=True)
aa=(vb+vc)*TT/(2*sp.pi); aB=vb*TT/(2*sp.pi)
MCs=vb**2*aa**2/(GG*aB)   # M_B v_B^2/a_B = G M_B M_C/a^2
MBs=vc**2*aa**2/(GG*(vc*TT/(2*sp.pi)))
print(sp.simplify(MBs), sp.simplify(MCs), sp.simplify(MBs+MCs - (vb+vc)**3*TT/(2*sp.pi*GG)))
# Kepler 3rd check
print('Kepler', sp.simplify(4*sp.pi**2*aa**3/(GG*TT**2) - (MBs+MCs)))

# 登録した答えとの照合（二体の運動方程式を数値積分して作った λ1(t), λ2(t) を「観測」し、答えの式で元の値に戻るかを見る）
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*max(abs(float(a)),abs(float(b)))
_tex=[]                                  # 名前、計算、答え
def _obs(tag,Ma,Mb,D,Vs,Gs,cs,Rs):       # 質量 Ma, Mb、距離 D、重心の速さ Vs。観測者は -x の向きのはるか遠方（+x が遠ざかる向き）
    l0=1/(Rs*(1/2**2-1/4**2))            # hc/λ=hcR(1/2²-1/4²)
    ra,rb=D*Mb/(Ma+Mb),D*Ma/(Ma+Mb); ua,ub=np.sqrt(Gs*Mb*ra)/D,np.sqrt(Gs*Ma*rb)/D      # M u²/r = G Ma Mb/D²
    def rhs(t,y):
        dx,dy=y[2]-y[0],y[3]-y[1]; q=Gs/np.hypot(dx,dy)**3
        return [*y[4:],Mb*dx*q,Mb*dy*q,-Ma*dx*q,-Ma*dy*q]
    P=2*np.pi*ra/ua; S=solve_ivp(rhs,(0,1.2*P),[ra,0,-rb,0,Vs,ua,Vs,-ub],rtol=1e-11,atol=1e-12,dense_output=True).sol
    la=lambda t: l0*(1+S(t)[4]/cs); lb=lambda t: l0*(1+S(t)[6]/cs); df=lambda t: la(t)-lb(t)
    g=np.linspace(.01*P,1.15*P,400); d=np.array([df(t) for t in g]); i=np.where(d[:-1]*d[1:]<0)[0]
    z=[brentq(df,g[k],g[k+1],xtol=1e-13) for k in i]; ta=z[0]; lA=la(0)
    assert abs(df(0))<1e-9*l0 and len(z)==2
    back=brentq(lambda t: np.dot(S(t)[:2]-S(t)[2:4],[0,1]),.9*P,1.1*P,xtol=1e-13)          # 実際に1周して元の向きに戻る時刻
    _tex.extend([(tag+'1 λ0',l0,16/(3*Rs)),(tag+'2 T',back,2*ta)])
    for h,(p,q) in enumerate([(0,ta),(ta,z[1])]):     # 前半・後半どちらの最大でも式が成り立つ
        tm=minimize_scalar(lambda t:-abs(df(t)),bounds=(p,q),method='bounded',options={'xatol':1e-10}).x
        aB=la(tm)<lb(tm); lB,lC=sorted([la(tm),lb(tm)]); (mB,uB),(mC,uC)=((Ma,ua),(Mb,ub)) if aB else ((Mb,ub),(Ma,ua))
        k=tag+'前後'[h]
        _tex.extend([(k+'3 V',Vs,(lA-l0)/l0*cs),(k+'3 v_B',uB,(lA-lB)/l0*cs),(k+'3 v_C',uC,(lC-lA)/l0*cs),
                     (k+'4 M_B',mB,uC*(uB+uC)**2*ta/(np.pi*Gs)),(k+'4 M_C',mC,uB*(uB+uC)**2*ta/(np.pi*Gs)),(k+'5 距離',D,(uB+uC)*ta/np.pi)])
        assert (lA<(lB+lC)/2)==(mB>mC)                # どちらが重いか
_obs('a ',2.3,1.1,1.7,.31,1.3,47.,.83); _obs('b ',.9,3.4,2.6,.52,.7,61.,1.9)
for _n,_c,_a in _tex: assert _ok(_c,_a), (_n,_c,_a)
print('PHY-NUC-002：答えの式',len(_tex),'個と一致')

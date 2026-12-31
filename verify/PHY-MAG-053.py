# 帯電ダンベル：2球の運動方程式を，棒の拘束から毎時刻決まる張力つきで数値積分する
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,q,B,k,l,u=sp.symbols('m q B k l u',positive=True)
def sim(mn,qn,Bn,kn,ln,un,T):
    def forces(Y):
        P,Q,vP,vQ=Y[0:2],Y[2:4],Y[4:6],Y[6:8]
        r=P-Q; d=np.linalg.norm(r); rh=r/d
        FP=qn*np.array([vP[1]*Bn,-vP[0]*Bn])+kn*qn*qn/d**2*rh
        FQ=qn*np.array([vQ[1]*Bn,-vQ[0]*Bn])-kn*qn*qn/d**2*rh
        vr=vP-vQ
        S=(mn*vr@vr+r@(FP-FQ))/(2*d)    # d^2|r|^2/dt^2=0 から決まる張力
        return FP-S*rh,FQ+S*rh,S
    def f(t,Y):
        Y=np.asarray(Y); FP,FQ,_=forces(Y); return np.concatenate([Y[4:8],FP/mn,FQ/mn])
    y0=np.array([ln,0,-ln,0,0,3*un,0,un],float)
    so=solve_ivp(f,[0,T],y0,rtol=1e-11,atol=1e-13,dense_output=True)
    return so,forces
vals=[{m:0.5,q:1.2,B:2.0,k:0.3,l:0.9,u:1.3},{m:1.4,q:0.6,B:3.3,k:0.8,l:1.7,u:0.4}]
R={}
for kk,s in enumerate(vals):
    mn,qn,Bn,kn,ln,un=[s[x] for x in (m,q,B,k,l,u)]
    Tc=2*np.pi*mn/(qn*Bn); so,forces=sim(mn,qn,Bn,kn,ln,un,3*Tc)
    tt=np.linspace(0,3*Tc,30001); Y=so.sol(tt); G=(Y[0:2]+Y[2:4])/2
    # 重心の円：3周分の点に円を当てはめる
    A=np.c_[2*G[0],2*G[1],np.ones_like(G[0])]; c=np.linalg.lstsq(A,G[0]**2+G[1]**2,rcond=None)[0]
    RG=np.sqrt(c[2]+c[0]**2+c[1]**2); assert np.abs(np.hypot(G[0]-c[0],G[1]-c[1])-RG).max()<1e-7
    # 重心の周期：重心の速度がはじめと同じに戻る時刻
    VG=(Y[4:6]+Y[6:8])/2; g=lambda t:((so.sol(t)[4:6]+so.sol(t)[6:8])/2)[0]
    TG=brentq(g,0.75*Tc,1.25*Tc,xtol=1e-14)  # Vx が負→正（1周）に変わる点
    # 棒の角速度：棒の向きの角度の時間変化
    ang=np.unwrap(np.arctan2(Y[1]-Y[3],Y[0]-Y[2])); om=np.polyfit(tt,ang,1)[0]
    Ss=np.array([forces(Y[:,i])[2] for i in range(0,30001,500)]); assert Ss.std()<1e-7*abs(Ss.mean())
    # 速さの最大・最小と，最小になる最初の時刻
    sp_=lambda t: np.hypot(*so.sol(t)[4:6])
    spv=np.hypot(Y[4],Y[5]); i=np.argmin(spv[:15000])
    from scipy.optimize import minimize_scalar
    tm=minimize_scalar(sp_,bracket=(tt[i-5],tt[i],tt[i+5]),tol=1e-12).x
    # 一番はじめの極小を選ぶ
    idx=[j for j in range(1,len(spv)-1) if spv[j]<spv[j-1] and spv[j]<spv[j+1]][0]
    tm=minimize_scalar(sp_,bracket=(tt[idx-1],tt[idx],tt[idx+1]),tol=1e-12).x
    R[kk]=dict(RG=RG,TG=TG,cx=c[0],cy=c[1],om=om,S=Ss.mean(),vmax=spv.max(),vmin=sp_(tm),tm=tm)
    print(R[kk])
    # (4) u=qBl/m の場合：P，Q の軌跡の x,y の範囲から楕円の中心と半径
    u4=qn*Bn*ln/mn; so4,_=sim(mn,qn,Bn,kn,ln,u4,Tc); Y4=so4.sol(np.linspace(0,Tc,40001))
    def ell(X,Yy):
        cx=(X.max()+X.min())/2; cy=(Yy.max()+Yy.min())/2; ax=(X.max()-X.min())/2; ay=(Yy.max()-Yy.min())/2
        assert np.abs(((X-cx)/ax)**2+((Yy-cy)/ay)**2-1).max()<1e-6
        return cx,cy,ax,ay
    R[kk].update(zip(['pcx','pcy','pax','pay'],ell(Y4[0],Y4[1]))); R[kk].update(zip(['qcx','qcy','qax','qay'],ell(Y4[2],Y4[3])))
    assert abs(R[kk]['pcx']-R[kk]['qcx'])<1e-7
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','R_G',at('RG')),('1','T_G',at('TG')),('1','中心のx座標',at('cx')),('1','中心のy座標',at('cy')),('2','ω',at('om')),('3','S',at('S')),
  ('4','中心のx座標',at('pcx')),('4','中心のy座標',at('pcy')),('4','Pのx方向の半径',at('pax')),('4','Pのy方向の半径',at('pay')),('4','Qのx方向の半径',at('qax')),('4','Qのy方向の半径',at('qay')),
  ('5','最大値',at('vmax')),('5','最小値',at('vmin')),('5','時刻',at('tm'))],vals=vals,tol=1e-5)

# 磁場と平行な円柱の外側をすべる荷電物体：接線方向の運動方程式を数値積分し，垂直抗力をベクトルの力から求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,q,B,g,a,phi=sp.symbols('m q B g a φ',positive=True)

def motion(mn,gn,an):                                 # aφ'' = g sinφ （接線方向は重力だけ），φ(0)=1e-9 からほぼ静止で出発
    sol=solve_ivp(lambda t,y:[y[1],gn*np.sin(y[0])/an],[0,200*np.sqrt(an/gn)],[1e-9,0],rtol=1e-12,atol=1e-14,dense_output=True,
                  events=lambda t,y:y[0]-np.pi); return sol
def N_of(ph,mn,qn,Bn,gn,an,side):                     # side=+1：右（時計回り），-1：左
    # φ における速さ：運動方程式の解から（φ が単調に増える区間）
    sol=SOL[(mn,gn,an)]; t=brentq(lambda t: sol.sol(t)[0]-ph,0,sol.t_events[0][0]) if ph<np.pi else sol.t_events[0][0]
    w=sol.sol(t)[1]; v=an*w
    rhat=np.array([side*np.sin(ph),np.cos(ph),0]); that=np.array([side*np.cos(ph),-np.sin(ph),0])   # 位置の向き・速度の向き
    F=np.array([0,-mn*gn,0])+qn*np.cross(v*that,[0,0,Bn])
    return F@(-rhat)-mn*v**2/an                       # 外向きの N： m v^2/a = (F)·(-r̂) - N
def leave(mn,qn,Bn,gn,an,side):
    ps=np.concatenate([np.logspace(-7,-3,400),np.linspace(1.1e-3,np.pi-1e-6,4001)]); Ns=[N_of(p,mn,qn,Bn,gn,an,side) for p in ps]
    i=next(i for i in range(len(ps)) if Ns[i]<-1e-12*mn*gn) 
    return brentq(lambda p:N_of(p,mn,qn,Bn,gn,an,side),ps[i-1],ps[i],xtol=1e-14) if i>0 else 0.0

sets=[{m:0.7,q:1.3,g:9.8,a:0.45},{m:2.1,q:0.4,g:9.8,a:1.7}]
SOL={}; out=[]
for s in sets:
    mn,qn,gn,an=s[m],s[q],s[g],s[a]; SOL[(mn,gn,an)]=motion(mn,gn,an)
    B0=mn/qn*np.sqrt(2*gn/an)
    cR=np.cos(leave(mn,qn,B0,gn,an,+1)); cL=np.cos(leave(mn,qn,B0,gn,an,-1)); c0=np.cos(leave(mn,qn,0,gn,an,+1))
    # (4) 右で一周する最小の B：φ∈[0,π] で N≥0（下半分は上半分の鏡像）
    minN=lambda Bn: min(N_of(p,mn,qn,Bn,gn,an,+1) for p in np.linspace(1e-6,np.pi,2001))
    Bmin=brentq(minN,B0,20*B0,xtol=1e-13)
    # (5) 左で B→∞ のときの φ・B の極限
    Bbig=1e4*B0; lim=leave(mn,qn,Bbig,gn,an,-1)*Bbig
    out.append(dict(cR=cR,cL=cL,c0=c0,Bmin=Bmin,lim=lim))
    print('cosR=%.8f cosL=%.8f cos0=%.8f Bmin*q/(m sqrt(g/a))=%.8f'%(cR,cL,c0,Bmin*qn/(mn*np.sqrt(gn/an))))
# (1)(2) は φ を変えた値の組で比べる（N はベクトルから，v は運動方程式の解から）
vals=[]; Nr=[]; Nl=[]; V=[]
for s,(Bn,ph) in zip(sets*2,[(1.1,0.6),(0.3,1.2),(2.0,1.9),(0.8,2.6)]):
    t=dict(s); t[B]=Bn; t[phi]=ph; vals.append(t)
    sol=SOL[(s[m],s[g],s[a])]; tt=brentq(lambda x: sol.sol(x)[0]-ph,0,sol.t_events[0][0])
    V.append(s[a]*sol.sol(tt)[1]); Nr.append(N_of(ph,s[m],s[q],Bn,s[g],s[a],+1)); Nl.append(N_of(ph,s[m],s[q],Bn,s[g],s[a],-1))
at=lambda L:(lambda s: L[vals.index(s)])
k=lambda key:(lambda s: out[[(x[m],x[q]) for x in sets].index((s[m],s[q]))][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','v',at(V)),('2','N_右',at(Nr)),('2','N_左',at(Nl)),
                 ('3','右のcosφ',k('cR')),('3','左のcosφ',k('cL')),('3','磁場がないときのcosφ',k('c0')),('5','φ',lambda s: k('lim')(s)/s[B])], vals=vals, tol=1e-5)
# (4) の不等式：境目の B を式と比べる
for s,o in zip(sets,out): assert abs(o['Bmin']/(5*s[m]/(2*s[q])*np.sqrt(s[g]/s[a]))-1)<1e-8
print('(4) の境目の B も一致')

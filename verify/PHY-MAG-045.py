# 一様磁場（+z）と回転電場の中の荷電粒子：運動方程式を数値積分して半径・速さ・回転数・平均の加速を読み取る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
m,q,B,E0,w,t,v1=sp.symbols('m q B E_0 omega t v_1',positive=True)
def run(mn,qn,Bn,Ef,y0,T,n=4000):
    f=lambda tt,Y:[Y[2],Y[3],qn/mn*(Ef(tt)[0]+Y[3]*Bn),qn/mn*(Ef(tt)[1]-Y[2]*Bn)]
    return solve_ivp(f,[0,T],y0,rtol=1e-11,atol=1e-13,dense_output=True)
vals=[{m:0.8,q:1.7,B:1.1,E0:2.3,w:0.9,t:3.1,v1:5.0},{m:2.6,q:0.5,B:1.9,E0:0.7,w:0.2,t:20.0,v1:1.3}]
R={}
for k,s in enumerate(vals):
    mn,qn,Bn,En,wn=[s[x] for x in (m,q,B,E0,w)]; wc=qn*Bn/mn
    # (1) 回る向き：+x 向きに打ち出して y が負に曲がれば時計回り
    so=run(mn,qn,Bn,lambda tt:(0,0),[0,0,1,0],0.1/wc); assert so.y[1,-1]<0
    Tc=brentq(lambda tt: run(mn,qn,Bn,lambda x:(0,0),[0,0,1,0],tt).y[3,-1] if tt>0 else -1, 0.5*np.pi/wc, 1.5*np.pi/wc)  # v_y が再び0（半周）
    W1=np.pi/Tc
    # (2) 時計回りの回転電場 E0(cos wt, -sin wt)。半径 r で始めて円が保たれる r を探す
    Ecw=lambda tt:(En*np.cos(wn*tt),-En*np.sin(wn*tt))
    def dev(r):
        so=run(mn,qn,Bn,Ecw,[r,0,0,-wn*r],2*np.pi/wn); return np.hypot(*so.sol(np.pi/wn)[:2])-r
    rs=np.linspace(1e-3,50,2000); dv=[dev(x) for x in rs[:1]]
    # 粗く探してから brentq
    grid=np.geomspace(1e-3,1e3,200); g=[dev(x) for x in grid]
    i=[j for j in range(len(g)-1) if g[j]*g[j+1]<0][0]; r2=brentq(dev,grid[i],grid[i+1],xtol=1e-13)
    so=run(mn,qn,Bn,Ecw,[r2,0,0,-wn*r2],2*np.pi/wn); tt=np.linspace(0,2*np.pi/wn,500); Y=so.sol(tt)
    P=qn*(Ecw(tt)[0]*Y[2]+Ecw(tt)[1]*Y[3]); assert abs(P).max()<1e-6*qn*En*wn*r2
    # (3) 共鳴：静止から
    Er=lambda tt:(En*np.cos(wc*tt),-En*np.sin(wc*tt))
    so=run(mn,qn,Bn,Er,[0,0,0,0],s[t]+mn*s[v1]/(qn*En)+1)
    Y=so.sol(s[t]); v3=np.hypot(Y[2],Y[3]); e=Er(s[t]); assert abs(Y[2]*e[1]-Y[3]*e[0])<1e-7*v3*En
    t1=brentq(lambda tt: np.hypot(*so.sol(tt)[2:])-s[v1],1e-6,s[t]+mn*s[v1]/(qn*En)+0.9)
    tt=np.linspace(1e-6,t1,20001); Y=so.sol(tt); ang=np.unwrap(np.arctan2(Y[3],Y[2])); N=abs(ang[-1]-ang[0])/(2*np.pi)
    # (4) 反時計回り
    Eccw=lambda tt:(En*np.cos(wc*tt),En*np.sin(wc*tt))
    def dev4(r):
        so=run(mn,qn,Bn,Eccw,[-r,0,0,-wc*r],2*np.pi/wc); return np.hypot(*so.sol(np.pi/wc)[:2])-r
    grid=np.geomspace(1e-4,1e3,200); g=[dev4(x) for x in grid]
    i=[j for j in range(len(g)-1) if g[j]*g[j+1]<0][0]; r4=brentq(dev4,grid[i],grid[i+1],xtol=1e-13)
    # (5) 直線偏光の振動電場：長時間後の速さの傾き（数値で概算）
    Tl=100*2*np.pi/wc
    so=run(mn,qn,Bn,lambda tt:(En*np.cos(wc*tt),0),[0,0,0,0],Tl)
    tt=np.linspace(Tl/2,Tl,200001); Y=so.sol(tt); sp_=np.hypot(Y[2],Y[3]); slope=np.polyfit(tt,sp_,1)[0]
    R[k]=dict(W1=W1,r2=r2,v3=v3,N=N,r4=r4,slope=slope)
    print(R[k], 'theory slope', qn*En/(2*mn))
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# (5) 複素速度 u=v_x+i v_y について u'=-iω_c u+(q/m)E_0 cos ω_c t を厳密に解き，|u|/t の t→∞ の極限をとる
tt,s_=sp.symbols('tt s',positive=True); wc=q*B/m; a=q*E0/m
u=sp.exp(-sp.I*wc*tt)*sp.integrate(a*sp.cos(wc*s_)*sp.exp(sp.I*wc*s_),(s_,0,tt))
res=sp.diff(u,tt)-(-sp.I*wc*u+a*sp.cos(wc*tt))
for sv in vals:
    for tv in (0.3,1.7,5.2): assert abs(complex(res.subs(sv).subs(tt,tv).evalf()))<1e-10
re_,im_=sp.expand_complex(u).as_real_imag(); slope=sp.limit(sp.sqrt(sp.simplify(re_**2+im_**2))/tt,tt,sp.oo); print('slope =',slope)
check(__file__,[('1','ω_c',at('W1')),('2','r',at('r2')),('2','仕事率',0),('3','v',at('v3')),('3','N',at('N')),('4',"r'",at('r4')),('5','増加の割合',slope)],vals=vals,tol=1e-6)
for k,s in enumerate(vals):
    assert abs(R[k]['slope']/float(slope.subs(s))-1)<2e-2   # 数値積分の傾きとも合う
print('(5) 数値積分の平均の傾きとも一致')

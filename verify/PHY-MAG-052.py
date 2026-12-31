# 磁場中の3電子：3体の運動方程式を数値積分し，正三角形が保たれる角速度を探す．l0 は根が消える長さを数値で求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
m,e,B,k,l=sp.symbols('m e B k l',positive=True)
def sim(mn,en,Bn,kn,ln,w,T):
    r=ln/np.sqrt(3); P=[(r*np.cos(a),r*np.sin(a)) for a in (np.pi/2,np.pi/2+2*np.pi/3,np.pi/2+4*np.pi/3)]
    y0=[]
    for (x,y) in P: y0+= [x,y,-w*y,w*x]   # 反時計回り（w>0）
    def f(t,Y):
        out=[]
        for i in range(3):
            xi,yi,vx,vy=Y[4*i:4*i+4]; ax=ay=0
            for j in range(3):
                if j==i: continue
                dx,dy=xi-Y[4*j],yi-Y[4*j+1]; d3=(dx*dx+dy*dy)**1.5
                ax+=kn*en*en*dx/d3/mn; ay+=kn*en*en*dy/d3/mn
            ax+=-en*vy*Bn/mn; ay+=en*vx*Bn/mn    # -e v×B, B=+z
            out+=[vx,vy,ax,ay]
        return out
    return solve_ivp(f,[0,T],y0,rtol=1e-11,atol=1e-13,dense_output=True)
vals=[{m:0.5,e:1.2,B:2.0,k:0.3,l:1.9},{m:1.4,e:0.6,B:3.3,k:0.8,l:2.6}]
R={}
for kk,s in enumerate(vals):
    mn,en,Bn,kn,ln=[s[x] for x in (m,e,B,k,l)]
    F=np.hypot(*np.add(*[kn*en*en*np.array(d)/ln**3 for d in [(ln*np.cos(np.pi/3),ln*np.sin(np.pi/3)),(-ln*np.cos(np.pi/3),ln*np.sin(np.pi/3))]]))  # 2力の合成
    r=ln/np.sqrt(3)
    def dev(w):  # 少し回した後の G からの距離のずれ（向心力が不足なら外へ）
        so=sim(mn,en,Bn,kn,ln,w,0.3/abs(w)); x,y=so.y[0,-1],so.y[1,-1]; return np.hypot(x,y)-r
    wc=en*Bn/mn; grid=np.linspace(0.002*wc,0.998*wc,300); g=[dev(w) for w in grid]
    roots=[brentq(dev,grid[i],grid[i+1],xtol=1e-14) for i in range(len(g)-1) if g[i]*g[i+1]<0]
    assert len(roots)==2, roots
    # 時計回り（w<0）では常に外へずれる
    assert all(dev(-w)>0 for w in grid[::30])
    # 長く回しても三角形が保たれる
    for w in roots:
        so=sim(mn,en,Bn,kn,ln,w,6*np.pi/w); d=np.hypot(so.y[0]-so.y[4],so.y[1]-so.y[5]); assert abs(d-ln).max()<1e-5*ln
    # l0：中心向きの力の過不足 h(w)=e w r B - F - m r w^2 の最大値が 0 になる l
    def hmax(lv):
        rr=lv/np.sqrt(3); Fv=np.sqrt(3)*kn*en*en/lv**2
        res=minimize_scalar(lambda w: -(en*w*rr*Bn-Fv-mn*rr*w*w),bounds=(0,wc),method='bounded',options={'xatol':1e-13})
        return -res.fun, res.x
    l0=brentq(lambda lv:hmax(lv)[0],1e-3,50,xtol=1e-14); w0=hmax(l0)[1]
    # 遠く離れたとき（l を 30 l0）の遅い回転の速さ × l^2 を，今の l に換算した値
    lb=30*l0; rb=lb/np.sqrt(3); Fb=np.sqrt(3)*kn*en*en/lb**2
    wslow=brentq(lambda w: en*w*rb*Bn-Fb-mn*rb*w*w,1e-12,0.5*wc,xtol=1e-16)
    vlim=wslow*rb*lb**2/ln**2
    R[kk]=dict(F=F,roots=roots,l0=l0,w0=w0,sum=sum(roots),vlim=vlim)
    print(R[kk])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
root=lambda n:(lambda s: R[[i for i in range(2) if vals[i] is s][0]]['roots'][n])
check(__file__,[('1','F',at('F')),('2','ω',[root(0),root(1)]),
  ('3','l_0',at('l0')),('3','ω',at('w0')),('4','ω_1+ω_2',at('sum'))],vals=vals,tol=2e-6,skip={('5','v'):'l≫l0 の近似式なので下で別に確かめる'})
v=sp.sqrt(3)*k*e/(B*l**2)
for kk,s in enumerate(vals): assert abs(R[kk]['vlim']/float(v.subs(s))-1)<2e-3
print('(5) l=30 l0 の遅い回転の速さが近似式と 2e-3 以内で一致')

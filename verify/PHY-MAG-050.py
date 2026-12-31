# 壁 y=0 に沿って跳ねる荷電粒子：運動方程式を数値積分し，壁での弾性反射（v_y の反転）をくり返して平均の速度を求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m,q,B,v,al=sp.symbols('m q B v alpha',positive=True)
def hops(mn,qn,Bn,vn,a,sign=1,nh=6):
    """電荷 sign*q。最初の着地点・時刻・最高点の高さ・nh 回跳ねた後の平均の速度"""
    w=sign*qn*Bn/mn
    f=lambda t,Y:[Y[2],Y[3],w*Y[3],-w*Y[2]]
    ev=lambda t,Y:Y[1]; ev.terminal=True; ev.direction=-1
    Y=[0,0,vn*np.cos(a),vn*np.sin(a)] if sign>0 else [0,0,-vn*np.cos(a),vn*np.sin(a)]
    t0=0; first=None; hmax=0
    for k in range(nh):
        so=solve_ivp(f,[0,10*mn/(qn*Bn)],Y,events=ev,rtol=1e-12,atol=1e-14,dense_output=True,first_step=1e-6*mn/(qn*Bn))
        te=so.t_events[0][-1] if len(so.t_events[0]) and so.t_events[0][-1]>1e-9 else None
        if te is None:  # 発射直後の y=0 を除いて次の着地を取る
            raise SystemExit('no hit')
        ye=so.y_events[0][-1]
        hmax=max(hmax,max(so.sol(np.linspace(0,te,4001))[1]))
        t0+=te; Y=[ye[0],0.0,ye[2],-ye[3]]
        if first is None: first=(ye[0],te,ye[2],ye[3])
    return first,hmax,Y[0]/t0
vals=[{m:0.8,q:1.7,B:1.1,v:2.3,al:0.7},{m:2.6,q:0.5,B:1.9,v:0.9,al:2.4}]
R={}
for k,s in enumerate(vals):
    mn,qn,Bn,vn=s[m],s[q],s[B],s[v]
    Rn=mn*vn/(qn*Bn); Tn=2*np.pi*mn/(qn*Bn)
    (x1,t1,_,_),_,vb30=hops(mn,qn,Bn,vn,np.pi/6)
    (x150,_,_,_),h150,vb150=hops(mn,qn,Bn,vn,5*np.pi/6)
    _,_,vba=hops(mn,qn,Bn,vn,s[al])
    _,_,vbn=hops(mn,qn,Bn,vn,s[al],sign=-1)
    # 壁がないときの半径・周期：数値積分で一周して確認
    so=solve_ivp(lambda t,Y:[Y[2],Y[3],qn*Bn/mn*Y[3],-qn*Bn/mn*Y[2]],[0,Tn],[0,0,vn,0],rtol=1e-12,atol=1e-14,dense_output=True)
    pts=so.sol(np.linspace(0,Tn,2001)); rad=(pts[1].max()-pts[1].min())/2; assert np.allclose(so.y[:,-1],[0,0,vn,0],atol=1e-8)
    R[k]=dict(R=rad,T=Tn,x1=x1,t1=t1,vb30=vb30,x150=x150,vb150=vb150,h=h150,vba=vba,vbn=vbn)
    print(R[k])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','R',at('R')),('1','T',at('T')),('2','OP_1',at('x1')),('2','t_1',at('t1')),('2','v̄',at('vb30')),
  ('3','x_1',at('x150')),('3',"v̄'",at('vb150')),('3','h',at('h')),('4','v̄_x',at('vba')),('5',"v̄_x'",at('vbn'))],vals=vals,tol=1e-6)

# 磁場中で回る帯電導体球 1 と静止した導体球 2 の弾性衝突（電荷の等分）を，ローレンツ力の数値積分で追う
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
m,q,B,u=sp.symbols('m q B u',positive=True)

def fly(st, T):
    """st = [(mass, charge, pos, vel), ...]。B は -z（鉛直下向き）。dense 解を返す"""
    def rhs(t,Y):
        out=[]
        for i,(M,Q,_,_) in enumerate(st):
            vx,vy=Y[4*i+2],Y[4*i+3]
            F=Q*np.cross([vx,vy,0],[0,0,-Bn])
            out+= [vx,vy,F[0]/M,F[1]/M]
        return out
    Y0=sum([[*p,*v] for (_,_,p,v) in st],[])
    return solve_ivp(rhs,[0,T],Y0,rtol=1e-11,atol=1e-13,dense_output=True)

def meet(sol,T):                                     # 2球の距離が 0 になる最初の時刻
    ts=np.linspace(1e-6*T,T,20001); Y=sol.sol(ts); d=np.hypot(Y[0]-Y[4],Y[1]-Y[5])
    for i in range(1,len(ts)-1):
        if d[i]<=d[i-1] and d[i]<=d[i+1] and d[i]<0.05*r0n:
            r=minimize_scalar(lambda t: np.hypot(*(sol.sol(t)[0:2]-sol.sol(t)[4:6])),bounds=(ts[i-1],ts[i+1]),method='bounded',options={'xatol':1e-12})
            if r.fun<1e-5*r0n: return r.x
    raise RuntimeError('出会わない')

def elastic(m1,v1,m2,v2):                            # 1次元の弾性衝突（運動量保存・エネルギー保存を連立して解く）
    a,b=sp.symbols('a b'); s=sp.solve([m1*v1+m2*v2-m1*a-m2*b, m1*v1**2+m2*v2**2-m1*a**2-m2*b**2],[a,b])
    s=[x for x in s if abs(float(x[0])-v1)>1e-12][0]; return float(s[0]),float(s[1])

res=[]
for mn,qn,Bn,un in [(1.3,0.7,2.1,1.9),(0.6,2.2,0.8,3.1)]:
    r0n=mn*un/(qn*Bn); T0=2*np.pi*mn/(qn*Bn)
    # 小球 1 の円：K=(0,0)、O=(0,r0)、K を +x 向きに通るか確かめる（ローレンツ力が O を向く向き）
    F=qn*np.cross([un,0,0],[0,0,-Bn]); assert F[1]>0
    # 上から見た回転の向き：角運動量の z 成分（O まわり）が正なら反時計回り
    Lz=np.cross([0,-r0n,0],[un,0,0])[2]; assert Lz>0
    # 1回目の衝突（K で，小球 1 は +x 向き u）
    a1,a2=elastic(mn,un,3*mn,0.0); q1=q2=qn/2
    st=[(mn,q1,(0,0),(a1,0)),(3*mn,q2,(0,0),(a2,0))]
    # 衝突後の半径：数値積分した軌道の中心と半径
    sol=fly(st,1.2*6*T0); ts=np.linspace(0,2*T0,4001); Y=sol.sol(ts)
    c1=((Y[0].max()+Y[0].min())/2,(Y[1].max()+Y[1].min())/2); R1=(Y[0].max()-Y[0].min())/2
    c2t=np.linspace(0,6*T0,8001); Y2=sol.sol(c2t); R2=(Y2[4].max()-Y2[4].min())/2; c2=(Y2[5].max()+Y2[5].min())/2
    assert c1[1]<0 and c2>0                           # 小球 1 の中心は O と反対側、小球 2 は O の側
    t2=meet(sol,1.2*6*T0)
    Yc=sol.sol(t2); assert np.hypot(Yc[0],Yc[1])<1e-5*r0n   # 出会う点は K
    b1,b2=elastic(mn,Yc[2],3*mn,Yc[6]); assert abs(Yc[3])<1e-6 and abs(Yc[7])<1e-6
    # 2回目の後：小球 1 だけが回る。3回目の衝突までの時間
    sol2=fly([(mn,q1,(0,0),(b1,0)),(3*mn,q2,(0,0),(b2,0))],1.5*2*T0); t3=meet(sol2,1.5*2*T0)
    Y3=sol2.sol(t3); c1_,c2_=elastic(mn,Y3[2],3*mn,Y3[6])
    assert abs(c1_-a1)<1e-6 and abs(c2_-a2)<1e-6       # 3回目の直後は1回目の直後と同じ（電荷も q/2 ずつで同じ）
    res.append(dict(r0=r0n,T0=T0,v1=a1,v2=a2,r1=R1,r2=R2,t2=t2,v1p=b1,v2p=b2,Trep=t2+t3))
    print('r1/r0=%.6f r2/r0=%.6f t2/T0=%.6f t3/T0=%.6f v1p/u=%.6f v2p/u=%.2e'%(R1/r0n,R2/r0n,t2/T0,t3/T0,b1/un,b2/un))

vals=[{m:1.3,q:0.7,B:2.1,u:1.9},{m:0.6,q:2.2,B:0.8,u:3.1}]
_r0=sp.Symbol('r_0'); 
for s,R in zip(vals,res): s[_r0]=R['r0']
at=lambda k:(lambda s: res[vals.index(s)][k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1','r_0',at('r0')),('1','T_0',at('T0')),('2','v_1',at('v1')),('2','v_2',at('v2')),('2','r_1',at('r1')),('2','r_2',at('r2')),
                 ('3','t_2',at('t2')),('4','v_1′',at('v1p')),('4','v_2′',at('v2p')),('5','T_rep',at('Trep'))], vals=vals, tol=2e-5)

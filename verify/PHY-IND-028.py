# コンデンサーで駆動される並列の2本の導体棒：糸ありは時間を刻んで追い、糸なしは行列の固有値で厳密に解く
import numpy as np
def ans(m,b,C,r1,r2,Q):
    u=b*Q/(2*m+C*b*b);H=m*Q*Q/(C*(2*m+C*b*b));return u,H,r2/(r1+r2)*H,(r2-r1)/(r1+r2)*m*u,(r2-r1)*m*u/b**2
near=lambda x,y,e=1e-7:abs(x-y)<=e*max(abs(y),1e-12)
def tied(m,b,C,r1,r2,Q,n=40000):           # 糸あり。4次のルンゲ・クッタ
    def f(y):
        V=y[0]/C-b*y[1];i1,i2=V/r1,V/r2;a=b*(i1+i2)/(2*m);T=m*a-b*i2         # Q の運動方程式 T+BLI2=ma
        return np.array([-(i1+i2),a,i1*i1*r1,i2*i2*r2,T]),i1,i2,T
    lam=(1/r1+1/r2)*(1/C+b*b/(2*m));h=30/lam/n;y=np.array([Q,0,0,0,0.0]);tmin=9e9
    _,i1,i2,T=f(y);assert near(i1,Q/C/r1) and near(i2,Q/C/r2) and near(T,b*Q*(r2-r1)/(2*C*r1*r2))            # (1)
    for k in range(n):
        k1,i1,i2,T=f(y);k2=f(y+h/2*k1)[0];k3=f(y+h/2*k2)[0];k4=f(y+h*k3)[0];y=y+h/6*(k1+2*k2+2*k3+k4)
        if k%400==0: assert near(T,b*(i1+i2)*(r2-r1)/(2*(r1+r2)),1e-6) and T>0 and near(i1*r1,i2*r2)          # (2)
    return y
for p in ((.1,.2,.2,1.,3.,1.),(.7,.5,1.3,.4,2.9,.6)):
    y=tied(*p,n=8000);u,H,H1,J,_=ans(*p);print('糸あり',y[1:],'答え',(u,H1,H-H1,J))
    assert near(y[1],u) and near(y[2]+y[3],H) and near(y[2],H1) and near(y[4],J)                              # (3)(4)
def free(m,b,C,r1,r2,Q):                   # 糸なし。y=(q,u1,u2)、y'=Ay
    A=np.array([[-(1/r1+1/r2)/C,b/r1,b/r2],[b/m/r1/C,-b*b/m/r1,0],[b/m/r2/C,0,-b*b/m/r2]])
    s=np.array([np.sqrt(m*C),1,1])         # y=s*z とおくと対称な行列になる
    w,V=np.linalg.eigh(A*s/s[:,None]);c=V.T@(np.array([Q,0,0])/s);k=int(np.argmax(w))
    assert abs(w[k])<1e-9*abs(w).max() and sorted(w)[1]<0      # 0 が1つ（最後の状態）、残りは減衰
    w[k]=0;d=(s[1:2]*V[1]-V[2])*c;rest=[j for j in range(3) if j!=k]
    t=np.concatenate([[0],np.geomspace(1e-4/abs(w).max(),40/min(abs(w[rest])),4000)])
    Y=np.einsum("tj,ij->ti",np.exp(np.outer(t,w))*c,V)*s
    return Y,sum(-d[j]/w[j] for j in rest)
rng=np.random.default_rng(1);worst=9e9
for i in range(200):
    m,b,C=rng.uniform(.05,2),rng.uniform(.1,2)*rng.uniform(.1,1),rng.uniform(.01,5);r1=rng.uniform(.1,3);r2=r1*rng.uniform(1.01,10)
    Y,gap=free(m,b,C,r1,r2,1.);u,H,_,_,g=ans(m,b,C,r1,r2,1.);q,u1,u2=Y[-1]
    heat=1/(2*C)-q*q/(2*C)-m*(u1*u1+u2*u2)/2                                                                  # (5)
    assert near(u1,u) and near(u2,u) and near(heat,H) and near(gap,g),i
    worst=min(worst,((Y[:,1]-Y[:,2])/u).min())
print('糸なし200通り：答えと一致。P と Q の相対速度の最小（u_f との比）',worst);assert worst>-1e-9   # 追い越さない

# 磁場の境界をまたぐ棒とコンデンサー：小さな抵抗 r を残した回路の式を、磁場の中と外に分けて厳密に（行列の固有値で）解く。
# 境界での瞬間的な充放電や運動量の式は仮定しない。r を小さくすると答えに近づくことを確かめる
import numpy as np
m,k,B,l,C,A=1.3,2.0,0.9,0.8,1.1,0.7;b=B*l;M=C*b*b
def run(r):
    mats=[np.array([[0,1,0],[-k/m,0,0],[0,0,-1/(r*C)]]),                                # 外：放電するだけ
          np.array([[0,1,0],[-k/m,-b*b/(m*r),b/(m*r*C)],[0,b/r,-1/(r*C)]])]             # 中：i=(Blv-q/C)/r、力 -Bli
    sol=[(w,V,np.linalg.inv(V)) for w,V in map(np.linalg.eig,mats)]
    y=np.array([-A,0,0.0]);t=0.0;out=[]
    for n in range(5):                                                                   # 外→中→外→中→外
        s=n%2;w,V,Vi=sol[s];c=Vi@y;f=lambda u:((V*np.exp(w*u))@c).real
        side=1 if s else -1;u=1e-3;h=1e-3                                                # 境界を離れてから次に戻るまで
        while f(u)[0]*side>0: u+=h
        lo,hi=u-h,u
        for _ in range(60):
            q=(lo+hi)/2
            if f(q)[0]*side>0: lo=q
            else: hi=q
        us=np.linspace(0,hi,20001);xs=((V*np.exp(np.outer(us,w))[:,None,:])@c).real[:,0]
        E0=m*y[1]**2/2+k*y[0]**2/2+y[2]**2/2/C;ye=f(hi);after=f(40*r*C)                  # 充放電が済んだ直後
        E1=m*after[1]**2/2+k*after[0]**2/2+after[2]**2/2/C
        out.append(dict(T=hi,before=y[1],after=after[1],heat=E0-E1,ext=xs[np.argmax(abs(xs))]));y=ye;t+=hi
    return out
g=m/(m+M);w0=np.sqrt(k/m);J=k*A*A/2;v1=g*A*w0
def errs(r):
    o=run(r);u=[abs(o[i]['before']) for i in (1,3)]
    got=dict(v1=o[1]['after'],J1=o[1]['heat'],x1=o[1]['ext'],T1=o[1]['T'],出た速さ=-o[2]['after'],J2=o[2]['heat'],左端=o[2]['ext'],u1=u[0],u2=u[1],t2=sum(d['T'] for d in o[:3]),u3=abs(o[4]['ext'])*w0)
    ans=dict(v1=v1,J1=M/(m+M)*J,x1=A*np.sqrt(g),T1=np.pi*np.sqrt((m+M)/k),出た速さ=v1,J2=m*M/(m+M)**2*J,左端=-g*A,u1=A*w0,u2=g*A*w0,t2=1.5*np.pi/w0+np.pi*np.sqrt((m+M)/k),u3=g*g*A*w0)
    return got,ans
g1,ans=errs(1e-3);g2,_=errs(1e-4)
for n in ans:
    e1,e2=abs(g1[n]-ans[n]),abs(g2[n]-ans[n]);print(f'{n}: 計算 {g2[n]:.6f} 答え {ans[n]:.6f} 差 {e1:.1e} → {e2:.1e}')
    assert e2<3e-3*abs(ans[n]) and (e2<.2*e1 or e1<1e-9),n

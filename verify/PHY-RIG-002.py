# 斜めに引く直方体：張力を 0 から上げ、滑る・前へ傾く・後ろへ傾くのうち最初に起こるものを探す（方程式は二分法で解く）
import math
def state(a,b,mu,ph,T):                    # M = g = 1。重心のまわりのモーメントのつり合いから作用点を出す
    N=1-T*math.sin(ph);F=T*math.cos(ph)    # 垂直抗力（上向き）・静止摩擦力（後ろ向き）。重心から見て、糸は (a/2,b/2)、床は (x-a/2,-b/2)
    tau=a/2*T*math.sin(ph)-b/2*T*math.cos(ph)              # 張力（反時計回りが正。前が +x）
    # (x-a/2)*N - (-b/2)*(-F) + tau = 0
    return N,F,a/2+(b/2*F-tau)/N
def first(a,b,mu,ph):                      # 最初に起こることと、そのときの張力
    lim=1/math.sin(ph);best=(lim,'浮く')
    for name,g in (('滑る',lambda T:(lambda s:s[1]-mu*s[0])(state(a,b,mu,ph,T))),
                   ('前',lambda T:state(a,b,mu,ph,T)[2]-a),('後ろ',lambda T:-state(a,b,mu,ph,T)[2])):
        n=400;lo=0.0
        for k in range(1,n):
            hi=lim*k/n
            if g(hi)>=0:
                for _ in range(60):
                    m=(lo+hi)/2
                    if g(m)>=0: hi=m
                    else: lo=m
                best=min(best,(hi,name));break
            lo=hi
    return best
near=lambda x,y,e=1e-9:abs(x-y)<=e*max(1,abs(y))
for a,b,mu in ((1,1.5,.5),(1,1.3,.6),(.8,1.7,.35)):
    lo,hi=2*b/a-1/mu,2*b/a+1/mu
    for tv in (.3,1.2,2,4,6,9):
        ph=math.atan(tv);T,why=first(a,b,mu,ph);Ts=mu/(math.cos(ph)+mu*math.sin(ph))
        assert why==('前' if tv<lo else '後ろ' if tv>hi else '滑る'),(a,b,mu,tv,why)            # (3)
        if why=='滑る': assert near(T,Ts)                                                      # (1)
        N,F,x=state(a,b,mu,ph,.6*T);assert near(x,(a/2-.6*T*(a*math.sin(ph)-b*math.cos(ph)))/(1-.6*T*math.sin(ph)))   # (2)
    ends=[]
    for u,v,ok in ((0.01,(lo+hi)/2,1),((lo+hi)/2,50,0)):    # 範囲の両端を二分法で
        for _ in range(45):
            m=(u+v)/2
            if (first(a,b,mu,math.atan(m))[1]=='滑る')==bool(ok): v=m
            else: u=m
        ends.append(u)
    print('tanφ の範囲',ends,'答え',(lo,hi));assert near(ends[0],lo,1e-7) and near(ends[1],hi,1e-7)
Ts=[first(1,1.5,.5,math.atan(1+4*k/2000)) for k in range(1,2000)]                              # (4)
print('滑り出しの張力の最小',min(Ts),'答え',math.sqrt(2)/3)
assert all(w=='滑る' for _,w in Ts) and math.sqrt(2)/3<min(Ts)[0]<math.sqrt(2)/3+1e-3
assert first(1,1.5,.5,math.atan(.5))[1]=='前'

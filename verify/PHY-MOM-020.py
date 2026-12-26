# ロープをたぐってのぼる人：握った後にロープがたるみ，再び張る（ロープは引くことしかできない）
import sympy as sp, numpy as np
m,M,al,tau,g=sp.symbols('m M alpha tau g',positive=True)
T,b,aP=sp.symbols('T b aP')
s=sp.solve([sp.Eq(m*aP,T-m*g),sp.Eq(M*b,T-M*g),sp.Eq(aP,al-b)],[T,b,aP],dict=True)[0]
T,b,aP=s[T],s[b],s[aP]
assert sp.simplify(T-M*m*(2*g+al)/(M+m))==0
vP,vB=aP*tau,b*tau; yP,yB=aP*tau**2/2,b*tau**2/2
dE=m*vP**2/2+m*g*yP+M*vB**2/2+M*g*yB
assert sp.simplify(dE-T*al*tau**2/2)==0
# 握った後：余り = al*tau*s-g*s^2，s=al*tau/g で再び張る
s1=al*tau/g
yB2=yB+vB*s1-g*s1**2/2; yP2=yP+vP*s1-g*s1**2/2; vB2=vB-g*s1; vP2=vP-g*s1
assert sp.simplify(yP2+yB2-al*tau**2/2)==0
assert sp.simplify(yB2-(m*al*g-(M-m)*(g+al)**2)*tau**2/(2*(M+m)*g))==0
w=(M*vB2-m*vP2)/(M+m)
assert sp.simplify(w+(M-m)*(g+al)*tau/(M+m))==0
loss=m*vP2**2/2+M*vB2**2/2-(m+M)*w**2/2
assert sp.simplify(loss-m*M*al**2*tau**2/(2*(M+m)))==0
V2=w**2+2*(M-m)*g/(M+m)*yB2
assert sp.simplify(V2-tau**2*(M-m)*m*g*al/(M+m)**2)==0
H=al*tau**2/2+V2/(2*g)
assert sp.simplify(H-M*(M+3*m)*al*tau**2/(2*(M+m)**2))==0
print('symbolic OK')
# 片側拘束の時間発展（張力>=0，ロープが張る瞬間は完全非弾性）で確かめる
def sim(m,M,al,tau=1.0,g=9.8,dt=2e-6):
    assert m*al*g>(M-m)*(g+al)**2 and m*al>(M-m)*g
    mu=1/m+1/M
    yP=yB=vP=vB=0.0; L=0.0; t=0.0; ev={}; slack=False; landed=False
    while True:
        rate=al*t if t<tau else 0.0          # ロープに対する P の速さ
        acc=al if t<tau else 0.0
        # 張っているときの張力：aP+aB=acc
        if not slack:
            if t>=tau and 'grip' not in ev:
                ev['grip']=(vP,vB);
                if vP+vB>rate+1e-9: slack=True      # 縮む向き：張力では止められない
            if not slack:
                Tn=(acc+2*g)/mu
                aPn,aBn=Tn/m-g,Tn/M-g
        if slack: aPn=aBn=-g
        yP+=vP*dt+aPn*dt*dt/2; yB+=vB*dt+aBn*dt*dt/2; vP+=aPn*dt; vB+=aBn*dt; t+=dt
        if t<=tau: L=al*t*t/2
        if slack and yP+yB<=al*tau**2/2:     # 余りが 0：再び張る
            J=-(vP+vB)/mu; assert J>0        # 引く向きの撃力
            K0=m*vP**2/2+M*vB**2/2; vP+=J/m; vB+=J/M
            ev['t1']=t; ev['vB']=vB; ev['loss']=K0-m*vP**2/2-M*vB**2/2; slack=False
        if yB<0 and t>tau:
            assert 't1' in ev
            ev['V']=-vB; ev['H']=yP+vP**2/(2*g); return ev
for mv,Mv,av in [(60.,62.,6.),(1.,1.1,4.9),(1.,1.2,9.8),(1.,1.05,15.)]:
    e=sim(mv,Mv,av); G=9.8
    th=dict(t1=1+av/G,vB=-(Mv-mv)*(G+av)/(Mv+mv),loss=mv*Mv*av**2/(2*(Mv+mv)),
            V=np.sqrt(mv*(Mv-mv)*G*av)/(Mv+mv),H=Mv*(Mv+3*mv)*av/(2*(Mv+mv)**2))
    print({k:(round(e[k],4),round(th[k],4)) for k in th})
    for k in th: assert abs(e[k]-th[k])<2e-3*max(1,abs(th[k])),k
print('OK')

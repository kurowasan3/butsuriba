# 回路の微分方程式を積分して、電球の消費電力の時間平均を比べる
import math
r=10.0;X=10.0
def P(kind,w,dc=False,cyc=40,n=2000):
    src=(lambda t:1.0) if dc else (lambda t:math.sqrt(2)*math.sin(w*t))
    T=2*math.pi/w;dt=T/n;i=q=0.0;s=0.0
    for k in range(cyc*n):
        t=(k+.5)*dt
        if kind=='R': i=src(t)/(r+X)
        elif kind=='L': L=X; a=(src(t)-r*i)/L; i+=(src(t)-r*(i+a*dt/2))/L*dt
        else: C=1/X; a=(src(t)-q/C)/r; i=(src(t)-(q+a*dt/2)/C)/r; q+=i*dt
        if k>=(cyc-1)*n: s+=r*i*i/n
    return s
for k in 'RLC': print(k,P(k,1),P(k,2),P(k,1,True))
assert abs(P('R',1)-P('R',2))<1e-6 and abs(P('R',1)-P('R',1,True))<1e-6
assert P('L',2)<P('L',1)<P('L',1,True) and P('C',2)>P('C',1)>1e-3 and P('C',1,True)<1e-9

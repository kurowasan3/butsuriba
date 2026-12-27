# 広い円板の電荷を輪に分けて電場を足し、極板の近くと遠くで比べる。電位は電場を足し合わせて出す
import math
def disk(z,R=1e4,n=200000):        # 面密度 1、2πk=1 の単位
    s=0.0;u=math.log(1+R/z);du=u/n
    for k in range(n):
        r=z*(math.exp((k+.5)*du)-1);dr=(r+z)*du;s+=z*r*dr/(r*r+z*z)**1.5
    return s
E=lambda x:disk(x)+disk(5.0-x)       # 正の極板から x cm
a,b=E(1.0),E(4.0);print('P と Q の電場の比',a/b);assert abs(a/b-1)<1e-3 and abs(E(2.5)/a-1)<1e-3
f=100/0.05;n=1000;V=lambda x:sum(f*(0.05-x)/n for _ in range(n))
print(f,f*1e-9,V(.01),V(.04));assert abs(f-2000)<1e-9 and abs(V(.01)-80)<1e-6 and abs(V(.04)-20)<1e-6

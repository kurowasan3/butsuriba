# 磁束の時間変化から両コイルの電圧を出し、瞬間ごとの電力の収支から1次側の電流を出す
import math
N=20000;w=1.0;rms=lambda x:math.sqrt(sum(a*a for a in x)/len(x));dt=2*math.pi/N
def volt(flux):return [[n*(flux[(k+1)%N]-flux[k-1])/(2*dt) for k in range(N)] for n in(500,50)]
A=100*math.sqrt(2)/500
v1,v2=volt([A*math.sin(k*dt) for k in range(N)]);i2=[v/5.0 for v in v2]
i1=[b*c/a if abs(a)>1e-9 else 0 for a,b,c in zip(v1,v2,i2)]
print(rms(v1),rms(v2),rms(i2),rms(i1));assert abs(rms(v1)-100)<1e-3 and abs(rms(v2)-10)<1e-4 and abs(rms(i2)-2)<1e-4 and abs(rms(i1)-.2)<1e-4
assert rms(volt([0.3]*N)[1])==0      # 一定の磁束

# 1周期を細かく分けて、熱を足し合わせ、同じ熱を出す直流を二分法で探す
R=3.0;N=10000
def dc(p):
    a,b=0.0,100.0
    for _ in range(60): m=(a+b)/2;a,b=(m,b) if m*(m/R)<p else (a,m)
    return a
for lo,avg,pw,ve in((-6.0,0,12,6),(0.0,3,6,18**.5)):
    v=[6.0 if k<N/2 else lo for k in range(N)];p=sum(x*(x/R) for x in v)/N
    print(sum(v)/N,p,dc(p));assert abs(sum(v)/N-avg)<1e-9 and abs(p-pw)<1e-9 and abs(dc(p)-ve)<1e-6

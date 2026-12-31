# 改題（2026-12-30）：シャボン玉の中の圧力、外圧を変えたときの半径（等温・断熱）、外を真空にしたときの半径、2つのつなぎ
import sympy as sp, numpy as np
from scipy.optimize import brentq
p0,sig,r,gam=sp.symbols('p_0 sigma r gamma',positive=True)
def new_r(p0v,sv,rv,dp,k):    # (p0+4σ/r) r^(3k) 一定の厳密解
    C=(p0v+4*sv/rv)*rv**(3*k)
    return brentq(lambda x:(p0v+dp+4*sv/x)*x**(3*k)-C,rv*0.2,rv*5)
def slope(p0v,sv,rv,k):
    d=1e-7*p0v; return (new_r(p0v,sv,rv,d,k)-new_r(p0v,sv,rv,-d,k))/(2*d)
# 真空：4σ/x · x^3 = (p0+4σ/r) r^3
rinf=lambda p0v,sv,rv: brentq(lambda x:4*sv*x**2-(p0v+4*sv/rv)*rv**3,rv,1e6)
print('p-p0 =',4*2.5e-2/1.0e-2,' r_inf =',rinf(1.0e5,2.5e-2,1.0e-2))
# (5) 2つをつなぐ：全体の空気量一定・等温で、圧力をそろえる状態が r1=r2 の対称解のまわりで不安定なことを数値で
def total_dp(x,P0,s,N):       # 小さい方の半径 x、大きい方は残りの空気量から決まる：圧力差 (小)-(大)
    V=lambda rr:4/3*np.pi*rr**3; pin=lambda rr:P0+4*s/rr
    n1=pin(x)*V(x); n2=N-n1
    y=brentq(lambda rr:pin(rr)*V(rr)-n2,1e-6,1e3)
    return pin(x)-pin(y)
P0,s=1.0,0.05; ra=0.5; N=2*(P0+4*s/ra)*4/3*np.pi*ra**3
assert total_dp(0.49,P0,s,N)>0      # 少し小さくなった側の圧力が高い → さらに空気が出ていく（不安定）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{p0:1.0e5,sig:2.5e-2,r:1.0e-2,gam:1.4},{p0:3.0,sig:0.7,r:0.9,gam:1.67}]
check(__file__,[('1','p',p0+4*sig/r),('1','p-p_0の値',10.0),('2','Δr/Δp_0',lambda v:slope(v[p0],v[sig],v[r],1.0)),
 ('3','Δr/Δp_0',lambda v:slope(v[p0],v[sig],v[r],v[gam])),('4','r_∞',lambda v:rinf(v[p0],v[sig],v[r])),('4','r_∞の値',round(rinf(1.0e5,2.5e-2,1.0e-2),1))],vals=vals,tol=1e-5)

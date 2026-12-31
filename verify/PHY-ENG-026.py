# PHY-ENG-026: 風より速く走る車。連立方程式を数値で解いて確かめる
import numpy as np, sys, pathlib
from scipy.optimize import fsolve, brentq
def solve(D,V,w,eta):
    f=lambda x:[x[1]-x[0]-D, x[1]*(V-w)-eta*x[0]*V]   # x=(Dw,T)
    Dw,T=fsolve(f,[D,2*D],xtol=1e-14); return Dw,T
sets=[dict(D=2.0,V=9.0,w=4.0,η=0.7,θ=0.6),dict(D=0.7,V=5.0,w=3.5,η=0.5,θ=1.1)]
# 下限: Dw>0 となる η の境界を数値で（Dw が発散する点）
def etamin(V,w):
    return brentq(lambda e: w-(1-e)*V, 0, 1)   # Dw の分母（(1)を使わず，Dw(η)が正→発散の境を探す）
def etamin2(D,V,w):
    # η を下げていき，Dw が正で有限な最小の η を二分法で
    lo,hi=0.0,1.0
    for _ in range(200):
        m=(lo+hi)/2; Dw,T=solve(D,V,w,m)
        if Dw>0 and np.isfinite(Dw) and abs(Dw)<1e12: hi=m
        else: lo=m
    return hi
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
Dw3,T3=solve(1.0,3.0,1.0,0.8)
P5=Dw3*1.0
assert abs(P5-(1.0*(3-1)+(1-0.8)*Dw3*3))<1e-9
exact=[('1','D_w',lambda s:solve(s['D'],s['V'],s['w'],s['η'])[0]),('2','ηの下限',lambda s:etamin2(s['D'],s['V'],s['w'])),
 ('4','ηの下限',lambda s:etamin2(s['D'],s['V'],s['w']*np.cos(s['θ'])))]
check(__file__,exact,vals=sets,tol=1e-6,skip={('3','D_w'):'下',('3','T'):'下',('4','η_1'):'下',('5','仕事率'):'下'})
check(__file__,[('3','D_w',Dw3),('3','T',T3),('4','η_1',etamin2(1.0,1.0,np.cos(np.pi/3))),('5','仕事率',P5)],vals={'D':1.0,'w':1.0},tol=1e-6,skip={(a,b):'上で比べた' for a,b,_ in exact})

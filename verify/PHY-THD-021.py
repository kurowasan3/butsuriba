# 改題（2026-12-30）：熱容量 K の H（4T0）、L（T0）の間で、定積の接触と断熱変化のサイクルを回す。止まる温度と仕事
import sympy as sp, numpy as np
R,K,T0,TH,TL,tau=sp.symbols('R K T_0 T_H T_L tau',positive=True)
def simulate(tv,Kc=3000.0,Rv=1.0,T0v=1.0):
    # 有限の K で、接触ごとに X と物体の温度をそろえる厳密な計算（cv=3R/2）
    cv=1.5*Rv; Kv=Kc*cv; th,tl=4*T0v,T0v; x=tv*tl; W=0.0
    for _ in range(2000000):
        # ① 定積で H と接触
        tf=(cv*x+Kv*th)/(cv+Kv); qh=cv*(tf-x); th=tf; x=tf/tv
        tf=(cv*x+Kv*tl)/(cv+Kv); ql=cv*(x-tf); tl=tf; x=tf*tv
        W+=qh-ql
        if qh<1e-12*Kv*T0v: break
    return th,tl,W,Kv
th,tl,W,Kv=simulate(9/4)
print('final',th,tl,'W/K',W/Kv)
assert abs(th-25/8)<2e-3 and abs(tl-25/18)<2e-3 and abs(W/Kv-35/72)<2e-3
ws={t:simulate(t,Kc=600.)[2]/simulate(t,Kc=600.)[3] for t in (1.5,1.9,2.0,2.1,3.0)}
assert max(ws,key=ws.get)==2.0 and abs(ws[2.0]-0.5)<5e-3, ws
for t,w in ws.items(): assert abs(w-(t-1)*(4-t)/(2*t))<5e-3
# 1サイクルの熱（K→∞）を記号で
r=sp.Rational(9,4)
QH=sp.Rational(3,2)*R*(TH-r*TL); QL=sp.Rational(3,2)*R*(TH/r-TL)
assert sp.simplify(QL/QH-sp.Rational(4,9))==0
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{R:8.31,K:2.7,T0:300.,TH:900.,TL:200.,tau:1.7},{R:1.3,K:0.4,T0:1.1,TH:5.0,TL:0.9,tau:3.2}]
check(__file__,[('1','②の後',TH/r),('1','④の後',r*TL),('2','Q_H',QH),('2','Q_L',QL),('2','Q_L/Q_H',QL/QH),('2','e',1-QL/QH),
 ('3','T_H∞',lambda v:simulate(9/4)[0]*v[T0]),('3','T_L∞',lambda v:simulate(9/4)[1]*v[T0]),('4','W',lambda v:W/Kv*v[K]*v[T0]),('4','直接接触の温度',sp.Rational(5,2)*T0),
 ('5','W(τ)',K*T0*(tau-1)*(4-tau)/(2*tau)),('5','τ',2),('5','最大値',K*T0/2)],vals=vals,tol=3e-3)

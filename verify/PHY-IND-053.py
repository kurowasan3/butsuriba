# 超伝導コイルの消磁：回路の微分方程式 L dI_L/dt = r (I_P - I_L) を数値積分し，S の電流・熱・電源へ戻るエネルギーを求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
L,r,al,I0=sp.symbols('L r alpha I_0',positive=True)
def ramp(Ln,rn,aln,I0n,tail=40):
    T1=I0n/aln
    IP=lambda t: max(I0n-aln*t,0.0)
    f=lambda t,y:[rn*(IP(t)-y[0])/Ln, rn*(IP(t)-y[0])**2, rn*(IP(t)-y[0])*IP(t)]   # I_L, S の熱, 電源が受け取るエネルギー
    so=solve_ivp(f,[0,T1+tail*Ln/rn],[I0n,0,0],rtol=1e-10,atol=1e-12,dense_output=True,max_step=Ln/rn/5)
    ts=np.linspace(0,T1,20001); IS=np.array([IP(t) for t in ts])-so.sol(ts)[0]
    return so,ts,IS,T1
vals=[{L:2.0,r:1.5,al:0.3,I0:5.0},{L:0.7,r:3.0,al:1.1,I0:9.0}]
R={}
for i,s in enumerate(vals):
    Ln,rn,aln,I0n=[float(s[x]) for x in (L,r,al,I0)]
    so,ts,IS,T1=ramp(Ln,rn,aln,I0n)
    Is_inf=abs(IS[-1]); V=Ln*abs((so.sol(T1*0.9)[0]-so.sol(T1*0.9-1e-3)[0])/1e-3)
    # 時定数：|I_S| が最終値の 1-1/e になる時刻
    tc=brentq(lambda t: abs(np.interp(t,ts,IS))-(1-np.exp(-1))*Is_inf,1e-9,T1/2)
    R[i]=dict(IS=Is_inf,tc=tc,V=V)
    print(R[i])
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
# 数値：L=6.0, r=3.0, Imax=0.40, I0=40
Ln,rn,Imax,I0n=6.0,3.0,0.40,40.0
def peakIS(a): so,ts,IS,T1=ramp(Ln,rn,a,I0n); return abs(IS).max()
amax=brentq(lambda a: peakIS(a)-Imax,0.05,1.0,xtol=1e-12)
so,ts,IS,T1=ramp(Ln,rn,amax,I0n)
Qexact=so.y[1,-1]; Ereturn=so.y[2,-1]; U0=0.5*Ln*I0n**2
Qapprox=rn*(Ln*amax/rn)**2*T1           # 一定値とみなした熱
print('amax',amax,'t1',T1,'Q(一定とみなす)',Qapprox,'Q(厳密)',Qexact,'電源へ',Ereturn,'U0',U0)
assert abs(Qexact-Ereturn-U0)<1e-3*U0   # 電源がした仕事は負（受け取った） and abs(Qexact/95-1)<1e-2
# (5) S を I_P=0 のまま常伝導にする
f=lambda t,y:[-rn*y[0]/Ln, rn*y[0]**2]; s5=solve_ivp(f,[0,60*Ln/rn],[I0n,0],rtol=1e-11,atol=1e-12); I1=I0n; Q1=s5.y[1,-1]
# 記号の Q：一定とみなした熱を記号の組でも数値積分で（I_S を L α/r に固定して）
Qsym=lambda s: float(s[r])*(float(s[L])*float(s[al])/float(s[r]))**2*float(s[I0])/float(s[al])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','Sの電流の大きさ',I0n),('1','I_P',I0n),('2','I_S',at('IS')),('2','時定数',at('tc')),('2','V',at('V')),('3','α_max',amax),('3','t_1',T1),
  ('4','Q',Qsym),('4','Qの値',Qapprox),('4','U_0',U0),('5','I_1',I1),('5','Q_1',Q1)],vals=vals,tol=1e-4)

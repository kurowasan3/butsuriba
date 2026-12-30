# T20112-1: Dickson charge pump with diodes (switch + resistor model, optional forward drop VD)
import numpy as np
from scipy.integrate import solve_ivp
def settle(q,E,X,Y,N,VD,C=1.0,r=1e-3,T=0.5):
    # nodes 1..N pump caps (odd->X, even->Y), node N+1 output cap to G
    def volts(q):
        V=np.zeros(N+2); V[0]=E
        for k in range(1,N+1):
            V[k]=q[k-1]/C + (X if k%2==1 else Y)
        V[N+1]=q[N]/C
        return V
    def rhs(t,q):
        V=volts(q); i=[max(V[k]-V[k+1]-VD,0)/r for k in range(N+1)]
        return [i[k]-i[k+1] for k in range(N)]+[i[N]]
    s=solve_ivp(rhs,[0,T],q,method='LSODA',rtol=1e-10,atol=1e-12)
    qf=s.y[:,-1]; return qf, volts(qf)
def run(N,E,V0,VD,cycles):
    q=np.zeros(N+1)
    q,V=settle(q,E,0,0,N,VD); hist=[('init',V.copy())]
    for c in range(cycles):
        q,V=settle(q,E,V0,0,N,VD); hist.append(('a',V.copy()))
        q,V=settle(q,E,0,V0,N,VD); hist.append(('b',V.copy()))
    return hist
E,V0=5.0,6.0
h=run(2,E,V0,0.0,1)
for tag,V in h: print(tag,np.round(V,4))
print('expected init all',E,' after a: E+V0/3=',E+V0/3,' after b: out E+5V0/6=',E+5*V0/6,' node1=',E)
for N in (2,3,5):
    for VD in (0.0,0.7):
        hh=run(N,5.0,5.0,VD,400)
        print('N',N,'VD',VD,'out',round(hh[-1][1][N+1],4),'formula',5+N*5-(N+1)*VD)
print('N needed for >=30V:',[n for n in range(1,12) if 5+5*n-0.7*(n+1)>=30][0], 'out N=6:',5+30-0.7*7, 'N=5:',5+25-0.7*6)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
# 数値積分とは別に、ダイオードを1個ずつ「閉じうるなら電位差が V_D になるまで電荷を移す」を電荷が動かなくなるまでくり返す
def _set(q,cs,e,X,Y,vd):
    n=len(q); pot=lambda k: e if k==0 else q[k-1]/cs[k-1]+(0 if k==n else (X if k%2 else Y))
    for _ in range(200000):
        big=0
        for k in range(n):
            u=pot(k)-pot(k+1)-vd
            if u>1e-13:
                dq=u*cs[k] if k==0 else u*cs[k-1]*cs[k]/(cs[k-1]+cs[k])
                q[k]+=dq; big=max(big,u)
                if k: q[k-1]-=dq
        if big<1e-12: break
    return [pot(k) for k in range(n+1)]
def _pump(N,e,v0,vd,cs=None,cyc=2000):
    cs=cs or [1.0]*(N+1); q=[0.0]*(N+1); h=[_set(q,cs,e,0,0,vd)]
    for c in range(cyc):
        old=list(q); h.append(_set(q,cs,e,v0,0,vd)); h.append(_set(q,cs,e,0,v0,vd))
        if max(abs(a-b) for a,b in zip(old,q))<1e-11: break
    return h
_vals=[{'E':4.7,'V_0':3.3,'V_D':.41,'N':5},{'E':2.9,'V_0':5.2,'V_D':.63,'N':4}]
_r=[_pump(2,s['E'],s['V_0'],0) for s in _vals]
_at=lambda i,k: (lambda s: _r[[j for j,v in enumerate(_vals) if v==s][0]][i][k])
_o=[_pump(s['N'],s['E'],s['V_0'],s['V_D'])[-1][-1] for s in _vals]
for _s,_h in zip(_vals,_r):
    for (_,_v),_w in zip(run(2,_s['E'],_s['V_0'],0.0,1),_h): assert max(abs(_v-np.array(_w)))<1e-5     # 微分方程式の数値積分と
    _g=_pump(2,_s['E'],_s['V_0'],0,[1.7,.6,2.9]); assert max(abs(np.array(_g[-2:])-np.array(_h[-2:])).ravel())<1e-7   # 定常状態は容量によらない
for _N in (2,3,5): assert max(abs(run(_N,5.0,5.0,.7,40)[-1][1]-np.array(_pump(_N,5.0,5.0,.7,cyc=40)[-1])))<1e-4      # 40 往復後を、数値積分と同じ回数で比べる
_out=[_pump(n,5.0,5.0,.7)[-1][-1] for n in range(1,9)]; _Nmin=[n for n,o in enumerate(_out,1) if o>=30][0]
print('N=1〜8 の出力',[round(o,4) for o in _out],'最小の N',_Nmin); assert all(b>a for a,b in zip(_out,_out[1:]))
check(__file__, [('1',f'V_{k}',_at(0,k)) for k in (1,2,3)]+[('2',f'{t}後のV_{k}',_at(i,k)) for i,t in ((1,'α'),(2,'β')) for k in (1,2,3)]
      +[('3','V_3',_at(-1,3))]+[('3',f'状態{t}のV_{k}',_at(i,k)) for i,t in ((-2,'α'),(-1,'β')) for k in (1,2)]
      +[('4','出力の電位',lambda s:_o[[j for j,v in enumerate(_vals) if v==s][0]]),('4','最小のN',_Nmin)], vals=_vals)
assert all(abs(h[-2][3]-h[-1][3])<1e-8 for h in _r)            # 出力はどちらの状態でも同じ

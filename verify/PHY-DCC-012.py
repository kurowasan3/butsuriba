# T20142-1 : 一部が影になった太陽電池の直列接続とバイパスダイオード（理想化モデル）
import numpy as np
from scipy.optimize import brentq
s,P,V0=1.0,1.0,1.0
r=1e-4; eps=1e-4          # r: V>V0 側の傾き（十分小），eps: V<V0 側のわずかな傾き（正則化）
def Vcell(I,Pk):
    Isc=s*Pk
    return V0+r*(Isc-I) if I<=Isc else V0-(I-Isc)/eps
def Vunit(I,Pk,diode):
    V=Vcell(I,Pk); return max(V,0.0) if diode else V
def solve(R,alpha,diode):
    F=lambda I: Vunit(I,P,diode)+Vunit(I,alpha*P,diode)-I*R
    I=brentq(F,0,5); return I,Vunit(I,P,diode),Vunit(I,alpha*P,diode)
def I_theory(R,alpha,diode):
    if not diode:
        return alpha*s*P if R<=2*V0/(alpha*s*P) else 2*V0/R
    if R<=V0/(s*P): return s*P
    if R<V0/(alpha*s*P): return V0/R
    if R<=2*V0/(alpha*s*P): return alpha*s*P
    return 2*V0/R
alpha=0.3; err=0
for diode in [False,True]:
    for R in np.linspace(0.05,12,240):
        I,V1,V2=solve(R,alpha,diode); err=max(err,abs(I-I_theory(R,alpha,diode)))
print('max |I-I_theory| =',err)
I,V1,V2=solve(1e-6,alpha,False); print('no diode R=0: I=%.4f V1=%.4f V2=%.4f  power absorbed by cell2=%.4f (th %.4f)'%(I,V1,V2,-I*V2,alpha*s*P*V0))
for alpha in [0.3,0.5,0.7]:
    Rs=np.linspace(0.01,20,40000)
    Pw=[solve(R,alpha,True)[0]**2*R for R in Rs]; k=int(np.argmax(Pw))
    print('alpha',alpha,' Pmax num %.4f th %.4f at R=%.3f'%(Pw[k],max(s*P*V0,2*alpha*s*P*V0),Rs[k]))
# コンデンサー充電（ダイオードあり）: dQ/dt = I(V_C)
alpha=0.3; C=1.0
def Ich(Vc):
    G=lambda I: Vunit(I,P,True)+Vunit(I,alpha*P,True)-Vc
    if G(0)<=0: return 0.0
    return brentq(G,0,5)
t,Q,dt=0.0,0.0,1e-4; marks=[]
while Q/C<2*V0*0.9999 and t<20:
    Q+=Ich(Q/C)*dt; t+=dt
    if not marks and Q/C>=V0*0.9999: marks.append(t)
print('time to V0: %.3f (th %.3f)  time to 2V0: %.3f (th %.3f)'%(marks[0],C*V0/(s*P),t,C*V0/(s*P)+C*V0/(alpha*s*P)))

# 登録した答えとの照合（電池と D の状態をすべて仮定し、矛盾の無いものだけを残す。電圧・電流の条件は問題文のまま）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import itertools
from scipy.optimize import minimize_scalar
_e=1e-12
def _st(pk,V0,D):   # 1組の状態：(名前, 決まる量, その値, 確かめる条件)。cur：電流が上限で V は自由、vol：V=V0、dio：D が導通して V=0
    a=[('cur','I',pk,lambda I,V:(V>=-_e if D else True) and V<=V0*(1+_e)),('vol','V',V0,lambda I,V:-_e<=I<=pk*(1+_e))]
    return a+[('dio','V',0,lambda I,V:I>=pk*(1-_e))]*D
def _sol(s,D,R=None,Vc=None):                  # 直列：電流は共通、V1+V2=RI（または V1+V2=Vc）。戻り値 [(状態, I, V1, V2)]
    out=[]
    for A,B in itertools.product(_st(s['s']*s['P'],s['V_0'],D),_st(s['alpha']*s['s']*s['P'],s['V_0'],D)):
        M,b=[],[]                              # 未知数 I,V1,V2
        for k,c in enumerate((A,B)): M.append([1,0,0] if c[1]=='I' else [0,k==0,k==1]); b.append(c[2])
        M.append([-R,1,1] if Vc is None else [0,1,1]); b.append(0 if Vc is None else Vc)
        if abs(np.linalg.det(np.array(M,float)))<1e-14: continue
        I,v1,v2=np.linalg.solve(np.array(M,float),b)
        if A[3](I,v1) and B[3](I,v2): out.append((A[0]+'-'+B[0],I,v1,v2))
    assert max([o[1] for o in out],default=0)-min([o[1] for o in out],default=0)<1e-9                 # 解の電流は1つ
    return out
def _bis(f,a,b):                               # f(a)≠f(b) となる境目
    fa=f(a)
    for _ in range(60): m=(a+b)/2; a,b=(m,b) if f(m)==fa else (a,m)
    return a
def _edges(s,D):                               # R を走査し、状態の並びと境目を出す
    r=s['V_0']/s['s']/s['P']; g=np.geomspace(.01*r,100*r/s['alpha'],300); n=lambda R:_sol(s,D,R)[0][0]; w=[n(R) for R in g]
    return [w[0]]+[y for x_,y in zip(w,w[1:]) if x_!=y],[_bis(n,u,v) for u,v,x_,y in zip(g,g[1:],w,w[1:]) if x_!=y]
_pw=lambda s,D,R: R*_sol(s,D,R)[0][1]**2
def _peak(s,D):                                # 消費電力の極大をすべて [(R, 電力)]
    r=s['V_0']/s['s']/s['P']; g=np.geomspace(.01*r,100*r/s['alpha'],400); p=[_pw(s,D,R) for R in g]
    o=[minimize_scalar(lambda R:-_pw(s,D,R),bounds=(g[i-1],g[i+1]),method='bounded',options=dict(xatol=1e-10)) for i in range(1,399) if p[i]>p[i-1] and p[i]>=p[i+1]]
    return [(m.x,-m.fun) for m in o]
def _tm(s,v):                                  # コンデンサーが電圧 v になる時刻 ∫C dV/I
    n=400; return sum(s['C']*v/n/_sol(s,1,Vc=(k+.5)*v/n)[0][1] for k in range(n))
_vend=lambda s:_bis(lambda v:bool(_sol(s,1,Vc=v)),.1*s['V_0'],5*s['V_0'])     # 電流を流せる電圧の上限
_sets=[dict(s=1.3,P=.7,V_0=1.9,alpha=.41,C=.83),dict(s=.6,P=2.1,V_0=.8,alpha=.47,C=2.7)]      # α は 0.5 倍、1.3 倍が 1/2 の両側になる値
_z=lambda s:_sol(s,0,1e-9)[0]
check(__file__, [('1','V_2',lambda s:_z(s)[3]),('1','受け取る電力',lambda s:-_z(s)[1]*_z(s)[3]),('4','V_0に達する時刻',lambda s:_tm(s,s['V_0'])),
                 ('4','十分後の電気量',lambda s:s['C']*_vend(s)),('4','その値に達する時刻',lambda s:_tm(s,_vend(s)*(1-1e-12)))], vals=_sets)
_r=lambda s:s['V_0']/s['s']/s['P']; _i=lambda s:s['s']*s['P']; _at=lambda D,R:lambda s:_sol(s,D,R(s))[0][1]
_big=lambda s:max(_peak(s,1),key=lambda m:m[1]); _lo,_hi=[lambda s,x_=x_:{**s,'alpha':s['alpha']*x_} for x_ in (.5,1.3)]   # α<1/2 と α>1/2 にする
_gain=_bis(lambda A:_big({**_sets[0],'alpha':A})[1]>_peak({**_sets[0],'alpha':A},0)[0][1]*(1+1e-9),.05,.95)       # D で得をする α の境目
_tex=[('1 境目',lambda s:_edges(s,0)[1][0],lambda s:2*_r(s)/s['alpha']),
      ('1 I 小',_at(0,lambda s:.9*_r(s)/s['alpha']),lambda s:s['alpha']*_i(s)),('1 I 大',_at(0,lambda s:3*_r(s)/s['alpha']),lambda s:2*s['V_0']/(3*_r(s)/s['alpha'])),
      ('2 境目1',lambda s:_edges(s,1)[1][0],_r),('2 境目2',lambda s:_edges(s,1)[1][1],lambda s:_r(s)/s['alpha']),('2 境目3',lambda s:_edges(s,1)[1][2],lambda s:2*_r(s)/s['alpha']),
      ('2 I①',_at(1,lambda s:.6*_r(s)),_i),('2 I②',_at(1,lambda s:1.2*_r(s)),lambda s:s['V_0']/(1.2*_r(s))),
      ('2 I③',_at(1,lambda s:1.7*_r(s)/s['alpha']),lambda s:s['alpha']*_i(s)),('2 I④',_at(1,lambda s:2.6*_r(s)/s['alpha']),lambda s:2*s['V_0']/(2.6*_r(s)/s['alpha'])),
      ('3 R（α<1/2）',lambda s:_big(_lo(s))[0],_r),('3 電力（α<1/2）',lambda s:_big(_lo(s))[1],lambda s:_i(s)*s['V_0']),
      ('3 R（α>1/2）',lambda s:_big(_hi(s))[0],lambda s:2*_r(s)/_hi(s)['alpha']),('3 電力（α>1/2）',lambda s:_big(_hi(s))[1],lambda s:2*_hi(s)['alpha']*_i(s)*s['V_0']),
      ('3 D なしの最大',lambda s:_peak(s,0)[0][1],lambda s:2*s['alpha']*_i(s)*s['V_0']),('3 α の境目',lambda s:_gain,lambda s:.5)]
for _s in _sets:
    assert _edges(_s,0)[0]==['vol-cur','vol-vol'] and _edges(_s,1)[0]==['cur-dio','vol-dio','vol-cur','vol-vol']      # 場合分けはこれで全部
    assert len(_peak(_s,0))==1 and len(_peak(_s,1))==2                        # 極大の数
    for _m,_c,_a in _tex: assert abs(_c(_s)/_a(_s)-1)<1e-6, (_m,_c(_s),_a(_s))
_h=sorted(_peak({**_sets[0],'alpha':.5},1)); assert abs(_h[0][1]/_h[1][1]-1)<1e-6      # α=1/2 は両方の R で同じ電力
print('PHY-DCC-012：記述の式',len(_tex),'個と一致')

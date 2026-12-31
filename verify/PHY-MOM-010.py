# ばねで支えた板と小球：接触を非常に硬いばね（減衰なし＝弾性衝突）で表し、小球・板・ばねの運動方程式を
# まとめて数値積分する（運動量保存・反発係数の式は使わない）
import numpy as np
from scipy.integrate import solve_ivp
class Run:   # 区間ごとに積分した結果をつないだもの（t, y, sol(t)）
    def __init__(self,segs): self.segs=segs; self.t=np.concatenate([q.t for q in segs]); self.y=np.concatenate([q.y for q in segs],axis=1)
    def sol(self,t):
        for q in self.segs:
            if q.t[0]<=t<=q.t[-1]: return q.sol(t)
        raise ValueError(t)
def sim(m,M,k,g,h,tend,Kc_ratio=1e7):
    Kc=Kc_ratio*k*(M/m)
    def f(t,y):
        z,vz,zb,vb=y                     # z：小球の高さ、zb：板の変位（つり合いの位置が 0、上向き正）
        c=Kc*(zb-z) if z<zb else 0.0
        return [vz,-g+c/m,vb,(-k*zb-c)/M]
    gap=lambda t,y:y[0]-y[2]; gap.terminal=True
    y=np.array([h,0,0,0.]); t=0.0; segs=[]; inside=False
    while t<tend:
        gap.direction=1 if inside else -1
        q=solve_ivp(f,[t,tend],y,method='DOP853',rtol=1e-11,atol=1e-14,max_step=(np.sqrt(m/Kc)/4 if inside else np.inf),dense_output=True,events=gap)
        segs.append(q); t=q.t[-1]; y=q.y[:,-1].copy()
        if q.status!=1: break
        inside=not inside
        if not inside and len(segs)>1: segs[-1].contact=True
    r=Run(segs); r.n=len(segs); return r
def contacts(s,m):
    out=[];i=0
    for j,q in enumerate(s.segs):
        if j%2==1: out.append((i,i+len(q.t)-1))
        i+=len(q.t)
    return out
def first(m,M,k,g,h):
    tf=np.sqrt(2*h/g); s=sim(m,M,k,g,h,tf*1.05+0.0)
    a,b=contacts(s,m)[0]; i=b+1
    return s.y[1,i],s.y[3,i]
m,M,k,g=0.05,0.15,40.0,9.8
h4=3*np.pi**2*m*g/(2*k)
tf=np.sqrt(2*h4/g); T0=2*np.pi*np.sqrt(M/k)
s=sim(m,M,k,g,h4,tf+T0/2+tf*1.5)
cs=contacts(s,m); print('contacts',len(cs))
(a1,b1),(a2,b2)=cs[0],cs[1]
v2,V2=s.y[1,b2+1],s.y[3,b2+1]; print('after 2nd',v2/np.sqrt(2*g*h4),V2/np.sqrt(2*g*h4))
apex=s.y[0,b1:a2].max(); print('apex after 1st / h',apex/h4)
ret=s.t[a2]-s.t[b1]; print('return time',ret,np.sqrt(2*h4/g))
zb_after=s.y[2,b2+1:]; print('board after 2nd max|z|',abs(zb_after).max(),' vs amplitude',abs(s.y[2,b1:a2]).max())
# 最小の h：小球が戻る瞬間に板がつり合いの位置を上向きに通過する（その時刻の板の速度が上向きで変位 0）
from scipy.optimize import brentq
def board_at_return(h):
    t=np.sqrt(2*h/g); s=sim(m,M,k,g,h,t*1.05); a,b=contacts(s,m)[0]
    v=s.y[1,b+1]; tr=s.t[b+1]+2*v/g; s=sim(m,M,k,g,h,tr*1.01); zb,vb=s.sol(tr)[2],s.sol(tr)[3]; return zb,vb
hs=brentq(lambda h:board_at_return(h)[0],0.5*h4,1.5*h4,xtol=1e-12); print('h found',hs,h4,board_at_return(hs))
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(m=0.05,M=0.15,k=40.0,g=9.8),dict(m=0.02,M=0.09,k=25.0,g=9.8)]
for _s in sets: _s['h']=3*np.pi**2*_s['m']*g/(2*_s['k'])*1.0   # (5) の答えの h は (4) の h なので、すべての小問をこの h で比べる
def after(s_,MM=None,h=None,n=1,tend=None):   # n 回目の接触が終わった直後の状態 (z, vz, zb, vb) と、その後の自由な区間
    mm=s_['m']; MM=MM or s_['M']; h=h or s_['h']; kk=s_['k']
    r=sim(mm,MM,kk,g,h,tend or np.sqrt(2*h/g)*1.5+(n-1)*(np.sqrt(2*h/g)+np.pi*np.sqrt(MM/kk))*1.2)
    return r.segs[2*n].y[:,0],r.segs[2*n]
def board_free(s_):      # 1回目の衝突の後の板だけの運動（ばね振り子）を数値積分：周期と振幅
    y0=after(s_)[0]; kk,MM=s_['k'],s_['M']; w=np.sqrt(kk/MM)
    q=solve_ivp(lambda t,y:[y[1],-kk*y[0]/MM],[0,30/w],[y0[2],y0[3]],rtol=1e-12,atol=1e-15,dense_output=True)
    t=np.linspace(0,30/w,300001); z=q.sol(t)[0]; up=t[1:][(z[:-1]<0)&(z[1:]>=0)]
    return np.mean(np.diff(up)),-z.min()
T0f=lambda s_:board_free(s_)[0]; A=lambda s_:board_free(s_)[1]
def third(s_,what):     # M=3m の場合
    y0,seg=after(s_,MM=3*s_['m'])
    ev=lambda t,y:y[0]; ev.terminal=True; ev.direction=-1          # 板と関係なく、小球だけの投げ上げ
    q=solve_ivp(lambda t,y:[y[1],-g],[0,10],[max(y0[0],0.0),y0[1]],events=ev,rtol=1e-12,atol=1e-14,dense_output=True)
    if what=='apex': return q.sol(np.linspace(0,q.t[-1],20001))[0].max()
    r=sim(s_['m'],3*s_['m'],s_['k'],g,s_['h'],np.sqrt(2*s_['h']/g)*1.2); c=r.segs[1]
    return q.t[-1]+(c.t[-1]-c.t[0])
def hmin(s_):
    global m,M,k
    m,M,k=s_['m'],3*s_['m'],s_['k']; h0=3*np.pi**2*m*g/(2*k); return brentq(lambda h:board_at_return(h)[0],0.5*h0,1.5*h0,xtol=1e-13)
def second(s_,i):
    mm=s_['m']; h=3*np.pi**2*mm*g/(2*s_['k']); y,_=after(dict(s_,h=h),MM=3*mm,h=h,n=2); return abs(y[1+2*i])
items=[('1','小球の速さ',lambda s_:first(s_['m'],s_['M'],s_['k'],s_['g'],s_['h'])[0]),('1','板の速さ',lambda s_:-first(s_['m'],s_['M'],s_['k'],s_['g'],s_['h'])[1]),
 ('2','T_0',T0f),('2','A',A),('3','高さ',lambda s_:third(s_,'apex')),('3','時間',lambda s_:third(s_,'time')),('4','h',hmin),('5','小球の速さ',lambda s_:second(s_,0))]
check(__file__,items,vals=sets,tol=2e-3,skip={('5','板の速さ'):'0 との比較は相対誤差で比べられないので下で絶対値を確かめる'})
for s_ in sets:
    r=second(s_,1)/np.sqrt(2*g*3*np.pi**2*s_['m']*g/(2*s_['k'])); print('board speed after 2nd / v0',r); assert r<2e-3

# M03-1: bouncing up a smooth incline
import sympy as sp, math
g,v0,al,th,e,t=sp.symbols('g v0 alpha theta e t',positive=True)
t1=2*v0*sp.sin(al)/(g*sp.cos(th)); T=sp.summation(t1*sp.Symbol('e')**sp.Symbol('k'),(sp.Symbol('k'),0,sp.oo))
T=t1/(1-e)
ttop=v0*sp.cos(al)/(g*sp.sin(th)); xmax=sp.simplify(v0*sp.cos(al)*ttop-g*sp.sin(th)*ttop**2/2)
print('xmax',xmax)
print('T<=ttop  <=>', sp.simplify(sp.solve(sp.Eq(T,ttop),e)[0]), '(e at boundary) -> tan a tan th = (1-e)/2')
print('T<=2ttop boundary e:', sp.simplify(sp.solve(sp.Eq(T,2*ttop),e)[0]))
# exact event-based simulation
def sim(v0v,alv,thv,ev,gv=9.8):
    gx=-gv*math.sin(thv); gy=-gv*math.cos(thv)
    tt=0; x=0; vx=v0v*math.cos(alv); vy=v0v*math.sin(alv)
    xmax=0; log=[]
    while vy>1e-12:
        dt=-2*vy/gy
        # max x during this hop
        if vx>0 and vx/(-gx)<dt: xmax=max(xmax,x+vx**2/(-2*gx))
        x+=vx*dt+0.5*gx*dt*dt; vx+=gx*dt; tt+=dt; xmax=max(xmax,x)
        vy=ev*vy; log.append((tt,x))
        if len(log)>2000: break
    if vx>0: xmax=max(xmax,x+vx**2/(-2*gx))
    return tt,xmax,vx,x,log
for (alv,thv,ev) in [(0.2,0.5,0.5),(0.6,0.5,0.5),(0.35,0.6,0.3)]:
    v0v=5; gv=9.8
    tt,xm,vx,x,log=sim(v0v,alv,thv,ev)
    Tp=2*v0v*math.sin(alv)/(gv*math.cos(thv))/(1-ev); tt_top=v0v*math.cos(alv)/(gv*math.sin(thv))
    print(f'al={alv},th={thv},e={ev}: T sim {tt:.6f} pred {Tp:.6f}; xmax sim {xm:.6f} pred {v0v**2*math.cos(alv)**2/(2*gv*math.sin(thv)):.6f}; tan a tan th={math.tan(alv)*math.tan(thv):.3f} (1-e)/2={(1-ev)/2}, 1-e={1-ev}; stops before top? {tt<tt_top}; sliding at return? {tt<2*tt_top}')
    if tt<2*tt_top:
        # sliding from tt: speed at x=0
        gx=-gv*math.sin(thv); vret=-math.sqrt(vx**2+2*(-gx)*x) if True else None
        print('   speed at O on return:',abs(vret),' pred v0 cos a=',v0v*math.cos(alv),' energy lost/m:',0.5*v0v**2-0.5*vret**2,' pred',0.5*(v0v*math.sin(alv))**2)

# 登録した答えとの照合（重力を成分で与え、衝突を1回ずつ追う。等比級数の和・答えの条件式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
def _run(g_,v_,a_,th_,e_,m_=1.):               # 斜面に沿う x・垂直な y。区間 (始まり, 長さ, x, vx) を並べ、跳ね終わった後は滑る区間を1つ足す
    gx,gy=-g_*np.sin(th_),-g_*np.cos(th_); t_=x_=0.; vx,vy=v_*np.cos(a_),v_*np.sin(a_); seg=[]; loss=[]
    while vy>1e-15*v_:
        dt=-2*vy/gy; seg.append((t_,dt,x_,vx)); x_+=vx*dt+gx*dt*dt/2; vx+=gx*dt; t_+=dt
        loss.append((t_,m_/2*vy*vy*(1-e_*e_))); vy*=e_                            # 衝突直前の y 成分は飛び出しと同じ大きさ。x 成分は変わらない
    seg.append((t_,np.inf,x_,vx)); out=dict(t1=seg[0][1],T=t_)
    for t0,dt,x0,u in seg:
        if 'top' not in out and 0<=u/-gx<=dt: out['top']=t0+u/-gx; out['xmax']=x0+u*u/(-2*gx)            # x 方向の速度が 0 になる所
        if 'top' in out and 'R' not in out:
            q=(u+np.sqrt(max(u*u-2*gx*x0,0)))/-gx                                # この区間で x=0 に戻るまで
            if q<=dt and t0+q>out['top']: out['R']=t0+q; out['vR']=abs(u+gx*q)
    out['loss']=sum(l for t0,l in loss if t0<=out['R']*(1+1e-12)); return out       # O に戻るまでの衝突で失う分の和
_sets=[dict(g=9.8,v_0=3.1,alpha=.41,theta=.53,e=.37,m=.7),dict(g=4.3,v_0=5.7,alpha=.7,theta=.6,e=.2,m=2.3)]
_r=lambda s,k:_run(s['g'],s['v_0'],s['alpha'],s['theta'],s['e'],s['m'])[k]
for s_ in _sets:                               # 1回目の飛行は運動方程式の数値積分とも比べる。滑って O を通る条件を満たす組であること
    ev=lambda t,y:y[1]; ev.terminal=True; ev.direction=-1; g_,v_,a_,h_=s_['g'],s_['v_0'],s_['alpha'],s_['theta']
    S=solve_ivp(lambda t,y:[y[2],y[3],-g_*np.sin(h_),-g_*np.cos(h_)],[0,99],[0,0,v_*np.cos(a_),v_*np.sin(a_)],events=ev,rtol=1e-11,atol=1e-13)
    assert abs(S.t_events[0][0]/_r(s_,'t1')-1)<1e-8 and _r(s_,'T')<=_r(s_,'R')
    assert abs(_r(s_,'loss')/(s_['m']/2*(v_**2-_r(s_,'vR')**2))-1)<1e-9             # 衝突ごとの損失の和＝運動エネルギーの差
    for e_ in np.linspace(.02,.98,25):                                          # x_max は e によらない。滑って通るなら速さ・損失も e によらない
        q=_run(g_,v_,a_,h_,e_,s_['m']); assert abs(q['xmax']/_r(s_,'xmax')-1)<1e-9
        if q['T']<=q['R']: assert abs(q['vR']/_r(s_,'vR')-1)<1e-9 and abs(q['loss']/_r(s_,'loss')-1)<1e-9
check(__file__, [('1','t_1',lambda s:_r(s,'t1')),('1','T',lambda s:_r(s,'T')),('2','x_max',lambda s:_r(s,'xmax')),
                 ('4','速さ',lambda s:_r(s,'vR')),('4','失われた力学的エネルギー',lambda s:_r(s,'loss'))], vals=_sets)
_rng=np.random.default_rng(1); _k=[0,0]         # (3)(4) α・θ・e の総当たり：条件式と、追った結果の前後が必ず合う
for _ in range(1500):
    h_=_rng.uniform(.02,1.5); a_=_rng.uniform(.01,np.pi/2-h_-.005); e_=_rng.uniform(.02,.97); q=_run(9.8,1.,a_,h_,e_); c=np.tan(a_)*np.tan(h_)
    assert (q['T']<=q['top'])==(c<=(1-e_)/2) and (q['T']<=q['R'])==(c<=1-e_) and q['t1']<q['R']; _k[0]+=q['T']<=q['top']; _k[1]+=q['T']<=q['R']
assert 100<_k[0]<_k[1]<1400
_tex=[]
for h_,e_ in [(.53,.37),(.81,.64)]:
    for n_,key,f_ in [('3 境目の tanα tanθ','top',(1-e_)/2),('4 境目の tanα tanθ','R',1-e_)]:
        b_=brentq(lambda a_:(lambda q:q['T']-q[key])(_run(9.8,1.,a_,h_,e_)),1e-3,np.pi/2-h_-1e-6,xtol=1e-13); _tex.append((n_,np.tan(b_)*np.tan(h_),f_,1e-6))
for _n,_p,_q,_e in _tex: assert abs(_p-_q)<=_e*abs(_q),(_n,_p,_q)
print('PHY-KIN-002：記述の式',len(_tex),'個と一致。総当たり 1500 組（(3) を満たす',_k[0],'、(4) を満たす',_k[1],'）')

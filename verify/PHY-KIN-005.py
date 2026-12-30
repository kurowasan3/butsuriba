# K20012-1 verification: fountain with absorbing/reflecting plate, arrival-time edge
import sympy as sp, numpy as np
V,g,D=sp.symbols('V g D',positive=True)
VD=sp.sqrt(2*g*D)
u=sp.sqrt(V**2-2*g*D)
t_ref=2*(V-u)/g
# check by explicit kinematics: rise to D time t1, fall from D with speed u: D = u t2 + g t2^2/2
t1=(V-u)/g
t2=sp.solve(sp.Eq(D,u*sp.Symbol('t2')+g*sp.Symbol('t2')**2/2),sp.Symbol('t2'))
t2=[x for x in t2 if sp.simplify(x.subs({V:3,g:1,D:1}))>0][0]
print('t_ref check:',sp.simplify(t1+t2-t_ref))
print('d t_ref/dV =',sp.simplify(sp.diff(t_ref,V)))
# V for t = t_c/2
tc=2*VD/g
print('V at t_c/2:',sp.solve(sp.Eq(t_ref,tc/2),V))
# numeric: g from given D,tc
Dn=0.800; tcn=0.8080
gn=8*Dn/tcn**2; print('g =',gn)
# Monte Carlo: uniform V in [0,5/4 VD], fraction arriving in [tc/2, tc]
gg=9.8; DD=0.8; vd=np.sqrt(2*gg*DD); tcc=2*vd/gg
Vs=np.random.default_rng(1).uniform(0,1.25*vd,2_000_000)
ts=np.where(Vs<vd,2*Vs/gg,2*(Vs-np.sqrt(np.maximum(Vs**2-2*gg*DD,0)))/gg)
print('fraction in [tc/2,tc]:',np.mean((ts>=tcc/2)&(ts<=tcc)),' expected 0.6')
print('max t / tc:',ts.max()/tcc,'  min t of reflected / tc:',ts[Vs>vd].min()/tcc)
# fast simulation check of reflected time with event-based integration for one V
from scipy.integrate import solve_ivp
Vt=1.2*vd
def rhs(t,y): return [y[1],-gg]
ev=lambda t,y: y[0]-DD; ev.terminal=True; ev.direction=1
s1=solve_ivp(rhs,[0,5],[0,Vt],events=ev,rtol=1e-12,atol=1e-12,max_step=1e-3)
th=s1.t_events[0][0]; vh=s1.y_events[0][0][1]
ev2=lambda t,y: y[0]; ev2.terminal=True; ev2.direction=-1
s2=solve_ivp(rhs,[0,5],[DD,-vh],events=ev2,rtol=1e-12,atol=1e-12,max_step=1e-3)
print('ivp reflected time',th+s2.t_events[0][0],' formula',float(t_ref.subs({V:Vt,g:gg,D:DD})))

# 登録した答えとの照合（位置の式の根を直接求めて最初に着く時刻を追う。戻る時刻・V_D の式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _hit(z0,v0_,z1,g_):                        # 高さ z0 から上向き v0_ で出て、高さ z1 に最初に着く時刻（着かなければ None）
    r_=[x.real for x in np.roots([-g_/2,v0_,z0-z1]) if abs(x.imag)<1e-12 and x.real>1e-12]; return min(r_) if r_ else None
def _arr(V_,g_,D_,plate):                      # z=0 に戻る時刻。plate：None 板なし、'stick' 吸着、'bounce' はね返す
    a_=_hit(0,V_,D_,g_) if plate else None
    if a_ is None: return _hit(0,V_,0,g_)
    return None if plate=='stick' else a_+_hit(D_,-(V_-g_*a_),0,g_)
def _edge(g_,D_):                              # 最高点（速度 0 の点）がちょうど D になる速さ
    top=lambda V_:(lambda t_:V_*t_-g_*t_*t_/2)(brentq(lambda t_:V_-g_*t_,0,1e3,xtol=1e-15))
    return brentq(lambda V_:top(V_)-D_,1e-6,1e2,xtol=1e-14)
_tc=lambda g_,D_:_arr(_edge(g_,D_),g_,D_,None)  # 上限（板に届かない原子の V→V_D の極限）
def _sup(g_,D_,plate):                         # 速さを走査した到着時刻の最大
    e_=_edge(g_,D_); return max(x for x in (_arr(V_,g_,D_,plate) for V_ in np.r_[np.linspace(.01,3,3000)*e_,e_*(1-1e-9),e_*(1+1e-9)]) if x is not None)
def _half(s):                                  # (4) t_c/2 に戻る、はね返った原子の速さを総当たり
    g_=9.8; D_=brentq(lambda x:_edge(g_,x)-s['V_D'],1e-3,1e2,xtol=1e-13); h_=_tc(g_,D_)/2
    f_=lambda V_:_arr(V_,g_,D_,'bounce')-h_; x_=np.linspace(1.0001,20,2000)*s['V_D']; y_=[f_(q) for q in x_]
    r_=[brentq(f_,p,q,xtol=1e-13) for p,q,a,b in zip(x_,x_[1:],y_,y_[1:]) if a*b<0]; assert len(r_)==1; return r_[0]
_g=brentq(lambda x:_tc(x,.800)-.808,1,30,xtol=1e-12)
_sets=[dict(V=5.3,g=9.7,D=.83,V_D=3.7),dict(V=3.1,g=2.3,D=1.9,V_D=6.1)]
assert all(s['V']>_edge(s['g'],s['D']) for s in _sets)
check(__file__, [('1','t',lambda s:_arr(s['V'],s['g'],s['D'],None)),('2','t_c',lambda s:_tc(s['g'],s['D'])),('2','g',round(_g,2)),
                 ('3','t',lambda s:_arr(s['V'],s['g'],s['D'],'bounce')),('4','打ち上げの速さ',_half)], vals=_sets)
for s in _sets:                                # (2)(3) 上限は板の種類によらず t_c、はね返った原子の t は V とともに減る
    c_,e_=_tc(s['g'],s['D']),_edge(s['g'],s['D'])
    for p in ('stick','bounce'): m_=_sup(s['g'],s['D'],p); assert c_*(1-1e-4)<m_<=c_*(1+1e-9),(p,m_,c_)
    assert np.all(np.diff([_arr(V_,s['g'],s['D'],'bounce') for V_ in np.linspace(1.0001,10,3000)*e_])<0)
_e=_edge(9.8,.8); _c=_tc(9.8,.8); _vs=(np.arange(20000)+.5)/20000*1.25*_e
_ar=np.array([_arr(V_,9.8,.8,'bounce') for V_ in _vs]); _in=(_ar>=_c/2)&(_ar<=_c)
assert _in[_vs>_e].all()                       # はね返る原子は全部この時間帯に着く
_tex=[('5 割合',_in.mean(),.6,1e-3),('3 上限/t_c',_sup(9.8,.8,'bounce')/_c,1,1e-3),('5 時間帯に入る速さの下限/V_D',_vs[_in].min()/_e,1/2,1e-3)]
for _n,_p,_a,_t in _tex: assert abs(_p-_a)<=_t*_a,(_n,_p,_a)
assert abs(th+s2.t_events[0][0]-_arr(Vt,gg,DD,'bounce'))<1e-8                    # 運動方程式の数値積分とも一致
print('丸める前：g =',_g,' 割合 =',_in.mean())
print('PHY-KIN-005：記述の数値',len(_tex),'個と一致')

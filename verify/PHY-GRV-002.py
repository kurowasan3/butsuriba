# M45-1: diametral tunnel through uniform earth; released from rest at r=2R above entrance.
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
g,R,r=sp.symbols('g R r',positive=True)
GM=g*R**2
vs=sp.sqrt(2*(GM/R-GM/(2*R))); print('(1) v at surface',sp.simplify(vs))
w=sp.sqrt(g/R)
A=sp.sqrt(R**2+vs**2/w**2); print('(2) amplitude',sp.simplify(A),' vmax',sp.simplify(A*w))
tin=2*sp.asin(R/A)/w; print('(3) t_in',sp.simplify(tin))
# outside: degenerate ellipse a=R (from 2R to focus O), period 2pi sqrt(a^3/GM)
Tell=2*sp.pi*sp.sqrt(R**3/GM)
frac=(sp.pi*R**2/4+R**2/2)/(sp.pi*R**2)
tout=sp.simplify(Tell*frac); print('(4) t_out',tout)
# direct integral check: t = int_R^{2R} dr / sqrt(2GM(1/r-1/(2R)))
tint=sp.integrate(1/sp.sqrt(2*GM*(1/r-1/(2*R))),(r,R,2*R))
print('    integral',sp.simplify(tint), ' diff',sp.N((tint-tout).subs({g:9.8,R:1})))
P=2*(2*tout+tin); print('(5) period',sp.simplify(P))
# numeric
gg,RR=9.8,6.4e6
def f(t,y):
    x=y[0]; a=-gg*x/RR if abs(x)<=RR else -gg*RR**2*np.sign(x)/x**2
    return [y[1],a]
ev=lambda t,y: y[1]; ev.direction=1
r_=solve_ivp(f,[0,30000],[2*RR,0],rtol=1e-12,atol=1e-6,max_step=2,events=ev)
print('num period',r_.t_events[0][:2],' th',float(P.subs({g:gg,R:RR})))
print('num vmax',np.abs(r_.y[1]).max(),' th',float((A*w).subs({g:gg,R:RR})))

# 登録した答えとの照合（引力は球を薄い円板に分けた和で確かめ、運動は区間ごとの数値積分で追う）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
def _field(x,g_,R_):                           # 一様な球が中心から x の点につくる引力（内向き正）。地表で g になる密度にする
    k=3*g_/(4*np.pi*R_)                        # G×密度
    d=lambda z:2*np.pi*k*np.sign(x-z)*(1-abs(x-z)/np.sqrt((x-z)**2+R_**2-z**2))
    return quad(d,-R_,min(x,R_),epsabs=1e-12)[0]+(quad(d,x,R_,epsabs=1e-12)[0] if x<R_ else 0)
def _acc(x,g_,R_): return -g_*x/R_ if abs(x)<=R_ else -g_*R_**2*np.sign(x)/x**2
def _run(x,v,stop,g_,R_,inside,dr=0):          # stop(x,v)=0 まで進めた (時間, x, v)。トンネルの中と外で力の式を分ける
    F=(lambda t,y:[y[1],-g_*y[0]/R_]) if inside else (lambda t,y:[y[1],-g_*R_**2*np.sign(y[0])/y[0]**2])
    ev=lambda t,y:stop(*y); ev.terminal=True; ev.direction=dr
    o=solve_ivp(F,[0,50*np.sqrt(R_/g_)],[x,v],method='DOP853',rtol=1e-12,atol=1e-13,events=ev); return o.t[-1],*o.y[:,-1]
def _calc(s):
    g_,R_=s['g'],s['R']
    for x in (.2,.55,.9,1.4,2.): assert abs(_field(x*R_,g_,R_)+_acc(x*R_,g_,R_))<1e-7*g_          # 中は距離に比例、外は 1/r²
    t1,x,v=_run(2*R_,0.,lambda x,v:x-R_,g_,R_,False); va=-v                    # S→A
    vo=-_run(R_,v,lambda x,v:x,g_,R_,True)[2]                                  # O での速さ
    t2,x,v=_run(R_,v,lambda x,v:x+R_,g_,R_,True,-1)                            # A→B
    t3,x3,_=_run(-R_,v,lambda x,v:v,g_,R_,False); assert abs(x3+2*R_)<1e-8     # B→外の最高点（O から 2R）
    t4,x,v=_run(x3,0.,lambda x,v:x+R_,g_,R_,False); t5,x,v=_run(-R_,v,lambda x,v:x-R_,g_,R_,True,1)
    t6,x6,_=_run(R_,v,lambda x,v:v,g_,R_,False); assert abs(x6-2*R_)<1e-8      # S に戻る
    h,xb,_=_run(R_,0.,lambda x,v:v,g_,R_,True,1); assert abs(xb+R_)<1e-8       # A で静かにはなす：B まで半周期
    return dict(va=va,vo=vo,tin=t2,tout=t1,T=t1+t2+t3+t4+t5+t6,q=(t1+t2+t3+t4+t5+t6)/(2*h))
_sets=[dict(g=9.7,R=1.37,m=.8),dict(g=2.3,R=.59,m=1.7)]
_res=[_calc(s) for s in _sets]; _f=lambda k:(lambda s:_res[[a['g'] for a in _sets].index(s['g'])][k])
check(__file__, [('1','v_A',_f('va')),('2','v_O',_f('vo')),('3','t_in',_f('tin')),('4','t_out',_f('tout')),('5','T',_f('T')),('5',"T/T'",_f('q'))], vals=_sets, tol=1e-7)
# (4) の「細長い楕円の極限」：S で横向きの小さい速さ e をつけた楕円軌道で、OS=2 から距離 1 まで落ちる時間（g=R=1）
def _thin(e):
    ev=lambda t,y:np.hypot(y[0],y[1])-1; ev.terminal=True
    return solve_ivp(lambda t,y:[y[2],y[3],*(-y[:2]/np.hypot(y[0],y[1])**3)],[0,9],[2,0,0,e],method='DOP853',rtol=1e-12,atol=1e-13,events=ev).t[-1]
_t0=_res[0]['tout']/np.sqrt(_sets[0]['R']/_sets[0]['g']); _dt=[abs(_thin(e)-_t0) for e in (.1,.05,.025)]
assert _dt[2]<2e-3 and all(3.5<a/b<4.5 for a,b in zip(_dt,_dt[1:]))            # ずれは e² に比例して 0 に近づく
print('PHY-GRV-002：t_out÷√(R/g) =',_t0,' T/T\' =',_res[0]['q'],' 楕円の極限とのずれ',_dt)

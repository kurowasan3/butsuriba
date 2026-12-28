# J103-1: field lines of +4Q at A(0,0) and -Q at B(l,0); flux-tube conservation
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
l=1.0; QA=4.0; QB=-1.0
def E(p):
    x,y=p; r1=np.hypot(x,y); r2=np.hypot(x-l,y)
    return np.array([QA*x/r1**3+QB*(x-l)/r2**3, QA*y/r1**3+QB*y/r2**3])
def rhs(s,p):
    Ev=E(p); return Ev/np.linalg.norm(Ev)
def hitB(s,p): return np.hypot(p[0]-l,p[1])-1e-3
hitB.terminal=True
def far(s,p): return np.hypot(p[0],p[1])-400
far.terminal=True
def trace(alpha,r0=1e-3):
    p0=[r0*np.cos(alpha), r0*np.sin(alpha)]
    sol=solve_ivp(rhs,[0,2000],p0,events=[hitB,far],rtol=1e-10,atol=1e-12,max_step=0.5)
    return sol
# null point
xs=sp.symbols('x',positive=True); print('null:',sp.solve(sp.Eq(4/xs**2,1/(xs-1)**2),xs))
for adeg in [30,41.41,55,59,61,90,120,150]:
    a=np.radians(adeg); sol=trace(a)
    x,y=sol.y[0,-1],sol.y[1,-1]
    if sol.t_events[0].size:
        # arrival angle at B measured from direction B->A (i.e. -x): phi
        phi=np.degrees(np.arctan2(y, -(x-l)))
        pred=np.degrees(np.arccos(1-4*(1-np.cos(a))))
        print(f'alpha={adeg}: ends at B, phi={phi:.3f}, pred={pred:.3f}')
    else:
        # asymptotic direction measured from center of charge (-l/3,0)
        g=np.degrees(np.arctan2(y, x+l/3)); g2=np.degrees(np.arctan2(y,x))
        c=1-(4*(1-np.cos(a))-2)/3; pred=np.degrees(np.arccos(c))
        print(f'alpha={adeg}: to infinity, gamma(from centroid)={g:.3f} (from A {g2:.3f}), pred={pred:.3f}')
print('cos alpha=3/4 ->',np.degrees(np.arccos(0.75)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_val=lambda x,s: float(x(s) if callable(x) and not hasattr(x,'subs') else sp.sympify(x).subs(s))   # 式か関数を、値の組 s で数にする
from scipy.optimize import brentq
from scipy.integrate import quad
_l,_Q,_e0,_al=sp.symbols('l Q epsilon_0 alpha',positive=True)
_S=[{_l:1.7,_Q:.8,_e0:.6,_al:.6}, {_l:.45,_Q:2.3,_e0:1.9,_al:.93}]
def _null(s):            # x 軸の全体を走査。電荷の位置をまたぐ区間は除く
    L_=s[_l]; f=lambda x_: 4*x_/abs(x_)**3-(x_-L_)/abs(x_-L_)**3; out=[]
    for lo,hi in ((-50,0),(0,1),(1,50)):
        g=L_*np.linspace(lo,hi,20001)[1:-1]; F_=f(g); out+=[brentq(f,g[i],g[i+1],xtol=1e-14) for i in np.nonzero(F_[:-1]*F_[1:]<0)[0]]
    assert len(out)==1; return out[0]
_num=lambda s: quad(lambda th_: 4*s[_Q]/(4*np.pi*s[_e0]*.01**2)*2*np.pi*.01**2*np.sin(th_),0,s[_al])[0]   # 小さな球面で電場×面積を足す
def _go(al,R=400.):      # 電気力線を数値でたどる（l=1）。('B', cosφ) か ('far', cosγ) と、P への最も近い距離
    f=lambda s_,p:(lambda v_:v_/np.hypot(*v_))(E(p)); b_=lambda s_,p:np.hypot(p[0]-1,p[1])-1e-3; b_.terminal=True
    g_=lambda s_,p:np.hypot(*p)-R; g_.terminal=True
    o=solve_ivp(f,[0,5*R],[1e-3*np.cos(al),1e-3*np.sin(al)],events=[b_,g_],rtol=1e-9,atol=1e-11)
    x_,y_=o.y[:,-1]; dP=np.hypot(o.y[0]-2,o.y[1]).min()
    if o.t_events[0].size: return 'B',(1-x_)/np.hypot(x_-1,y_),dP
    assert o.t_events[1].size; return 'far',(x_+1/3)/np.hypot(x_+1/3,y_),dP
_lo,_hi=.3,2.8                                          # B に入る・入らないの境目（数値の軌跡の二分法）
for _ in range(28): _md=(_lo+_hi)/2; _lo,_hi=(_md,_hi) if _go(_md,6.)[0]=='B' else (_lo,_md)
_a90=brentq(lambda x_:_go(x_,6.)[1],.6,.9,xtol=1e-9)    # B に x 軸と垂直に入る線
_g90=_go(np.pi/2)[1]; print('α0(度)',np.degrees(_lo),' cosα',np.cos(_a90),' cosγ',_g90)
check(__file__, [('1','Pの座標',[_null,0]), ('2','本数',_num), ('3','α_0',np.degrees(_lo)), ('4','cosφ',lambda s:_go(s[_al],6.)[1]),
                 ('4','cosα',np.cos(_a90)), ('5','cosγ',_g90)], vals=_S, tol=2e-5)
for _d in np.linspace(3,177,30): assert (_go(np.radians(_d),6.)[0]=='B')==(_d<60), _d      # 境目は1つだけ
assert _go(_lo,6.)[2]<.02 and _go(_hi,6.)[2]<.02        # 境目の線は P に近づく
assert _go(_lo-1e-6,6.)[1]<-.99 and _go(_hi+1e-6)[1]>.99      # 境目のすぐ内側は P の側から B へ、すぐ外側は x 軸に沿って遠方へ
print('PHY-ESF-012：境目の線の行き先も一致')

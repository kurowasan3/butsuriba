# T20161-1: ball Q (m) launched from top of ball P (2m) on floor, string length l.
import sympy as sp, numpy as np
m,g,l,v1,t=sp.symbols('m g l v1 t',positive=True)
M=2*m
vQ=(m-M)/(m+M)*v1; vP=2*m/(m+M)*v1
print('after jerk vQ,vP',vQ,vP,' KE check',sp.simplify(m*vQ**2/2+M*vP**2/2-m*v1**2/2),' p check',sp.simplify(m*vQ+M*vP-m*v1))
yG0=m*l/(m+M); VG=m*v1/(m+M)
yP1=yG0+VG*t-g*t**2/2-m*(l-v1*t)/(m+M); print('seg1 yP',sp.expand(yP1))
yP2=yG0+VG*t-g*t**2/2-m*(v1*t-l)/(m+M); print('seg2 yP',sp.expand(yP2))
print('land seg2 t=',sp.solve(sp.Eq(yP2,0),t))
# event-driven numeric simulation (true dynamics, no CM tricks)
def sim(v1v,gv=9.8,lv=1.0,mv=1.0,Mv=2.0):
    # state at jerk instant t=0: P at 0, Q at l, velocities after elastic jerk
    yP,yQ=0.0,lv; uP=2*mv/(mv+Mv)*v1v; uQ=(mv-Mv)/(mv+Mv)*v1v
    tt=0.0; dt=1e-6
    # analytic free flight between events; find events by fine stepping
    while True:
        # candidate event times: P hits floor, Q-P=0 (collision), Q-P=l (jerk)
        def pos(s): return yP+uP*s-gv*s*s/2, yQ+uQ*s-gv*s*s/2
        s=dt
        while True:
            a,b=pos(s)
            if a<0: return tt+s,'land'
            r=b-a
            if r<=0: ev='coll';break
            if r>=lv: ev='jerk';break
            s+=dt
        a,b=pos(s); va,vb=uP-gv*s,uQ-gv*s
        yP,yQ=a,b; tt+=s
        # elastic exchange between P and Q
        uP=((Mv-mv)*va+2*mv*vb)/(mv+Mv); uQ=((mv-Mv)*vb+2*Mv*va)/(mv+Mv)
for v1sq in [0.5,2.0,2.9]:
    vv=np.sqrt(v1sq*9.8)
    tl=sim(vv)
    th=4*vv/(3*9.8) if v1sq<=0.75 else 2*np.sqrt(1/(3*9.8))
    print('v1^2/gl=',v1sq,' sim landing',tl,' theory',th)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v0,_p,_q=sp.symbols('v0 _p _q')
_v1=sp.sqrt(sp.solve(sp.Eq(m*_v0**2/2,m*_p/2+m*g*l),_p)[0])        # (1) エネルギー（_p は速さの2乗）
_j=[d for d in sp.solve([sp.Eq(m*v1,m*_q+M*_p),sp.Eq(m*v1**2,m*_q**2+M*_p**2)],[_p,_q],dict=True) if d[_p]!=0][0]     # (2) P が _p，Q が _q
_tl=sp.solve(sp.Eq(yP2,0),t)[0]; _ul=-sp.diff(yP2,t).subs(t,_tl)     # (5) 衝突後の P の高さから
_v=[{m:.7,g:9.8,l:1.3,_v0:(4.1*9.8*1.3)**.5}, {m:1.9,g:9.8,l:.57,_v0:(3.3*9.8*.57)**.5}]     # 11/4<v0^2/gl<5
_v=[{**d,v1:float(_v1.subs(d))} for d in _v]
check(__file__, [('1','v_1',_v1), ('2','P の速度',_j[_p]), ('2','Q の速度',_j[_q]), ('5','着地する時刻',_tl), ('5','P の速さ',_ul)], vals=_v)
# (3)(4) 記述欄の式：衝突時刻 l/v1，着地時刻 4v1/(3g)，境界 v0^2=(11/4)gl
_y=lambda c0: -g*t**2/2+c0*t
_tc=sp.solve(sp.Eq((l+_y(_j[_q]))-_y(_j[_p]),0),t)[0]; assert sp.simplify(_tc-l/v1)==0
_tf=[q for q in sp.solve(sp.Eq(yP1,0),t) if q!=0][0]; assert sp.simplify(_tf-4*v1/(3*g))==0
_b=sp.solve(sp.Eq(_tf,_tc),v1)[0]; assert sp.simplify(_b**2+2*g*l-sp.Rational(11,4)*g*l)==0
for _c in (.5,.74,.76,2.0,2.9):
    _w=np.sqrt(_c*9.8); _e={g:9.8,l:1,v1:_w}
    assert abs(sim(_w)[0]/float((_tf if _c<.75 else _tl).subs(_e))-1)<2e-5

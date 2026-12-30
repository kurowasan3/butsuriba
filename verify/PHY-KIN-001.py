# M01-1 verification: projectile P vs block Q sliding on smooth incline
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
g,D,v,al,ph,t=sp.symbols('g D v alpha phi t',positive=True)
# ground frame
eS=sp.Matrix([sp.cos(ph),sp.sin(ph)]); eN=sp.Matrix([-sp.sin(ph),sp.cos(ph)])
P=v*t*sp.Matrix([sp.cos(ph+al),sp.sin(ph+al)])+sp.Matrix([0,-g*t**2/2])
Q=D*eS - sp.Rational(1,2)*g*sp.sin(ph)*t**2*eS
rel=sp.simplify(P-Q)
# (1) relative acceleration
arel=sp.simplify(sp.diff(rel,t,2)); print('a_rel',arel.T, 'dot eS',sp.simplify(arel.dot(eS)),'dot eN',sp.simplify(arel.dot(eN)))
# (2) normal comp zero at t1, tangential zero at t1
n=sp.simplify(rel.dot(eN)); s=sp.simplify(rel.dot(eS))
t1=sp.solve(sp.Eq(n/t,0),t)[0]; print('t1',sp.simplify(t1))
cond=sp.simplify(s.subs(t,t1)); print('tangential at t1 (=0 needed):',sp.simplify(sp.trigsimp(cond)))
print('check v^2 sin2a = gDcos: ', sp.simplify(cond.subs(D, v**2*sp.sin(2*al)/(g*sp.cos(ph)))))
# (3) fixed target min speed: range up the slope
R=sp.simplify((P.dot(eS)).subs(t, sp.solve(sp.Eq(P.dot(eN)/t,0),t)[0]))
print('range fixed:',sp.simplify(R))
Rmax=sp.simplify(R.subs(al,sp.pi/4-ph/2)); print('Rmax',sp.simplify(Rmax), ' expected v^2/(g(1+sin))', sp.simplify(Rmax - v**2/(g*(1+sp.sin(ph)))))
# numeric check of max over alpha
import math
for phv in [0.3,0.6]:
    f=sp.lambdify(al,R.subs({v:1,g:1,ph:phv}))
    A=np.linspace(0.001,math.pi/2-phv-0.001,20001); print(phv,max(f(A)),1/(1+math.sin(phv)))
# (4) collision point at v1, alpha=45
v1=sp.sqrt(g*D*sp.cos(ph)); tc=t1.subs({v:v1,al:sp.pi/4})
pos=sp.simplify((Q.dot(eS)).subs(t,tc)); print('collision pt along slope',sp.simplify(pos), sp.simplify(pos-D*(1-sp.tan(ph))))
# numeric ODE: integrate both, find min distance and check perpendicular height >=0
for phv,Dv in [(0.4,1.0),(1.0,1.0)]:
    gv=9.8; v1v=math.sqrt(gv*Dv*math.cos(phv)); a=math.pi/4
    def f(tt,y): return [y[2],y[3],0,-gv, y[6],y[7], -gv*math.sin(phv)*math.cos(phv), -gv*math.sin(phv)**2]
    y0=[0,0,v1v*math.cos(phv+a),v1v*math.sin(phv+a), Dv*math.cos(phv),Dv*math.sin(phv),0,0]
    T=2*v1v*math.sin(a)/(gv*math.cos(phv))
    sol=solve_ivp(f,[0,T],y0,rtol=1e-11,atol=1e-12,dense_output=True)
    yy=sol.y[:,-1]; print('phi',phv,'gap at T',math.hypot(yy[0]-yy[4],yy[1]-yy[5]),'pos along slope',yy[0]*math.cos(phv)+yy[1]*math.sin(phv),'pred',Dv*(1-math.tan(phv)))
    ts=np.linspace(0,T,2001); Y=sol.sol(ts); h=-Y[0]*math.sin(phv)+Y[1]*math.cos(phv); print(' min height above slope',h.min(), 'launch angle from horiz deg',math.degrees(phv+a))

# 登録した答えとの照合（重力と斜面の拘束から2物体の加速度を成分で作り、位置を時刻で追う。答えの式・到達距離の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, minimize_scalar
def _acc(g_,ph_):                              # 斜面方向・垂直方向の単位ベクトルと、P・Q の加速度。Q の垂直抗力は斜面を離れない条件で決める
    es,en=np.array([np.cos(ph_),np.sin(ph_)]),np.array([-np.sin(ph_),np.cos(ph_)]); G=np.array([0,-g_])
    return es,en,G,G-(G@en)*en
def _land(g_,ph_,a_,v_):                       # P が最初に斜面の高さへ戻る時刻と、そのときの斜面に沿った位置
    es,en,G,_=_acc(g_,ph_); u=v_*np.array([np.cos(ph_+a_),np.sin(ph_+a_)]); t_=-2*(u@en)/(G@en)
    return t_,(u*t_+G*t_*t_/2)@es
def _hit(g_,D_,ph_,a_,move=True):              # 角 a_ で投げて Q に当たる速さ（当たらなければ inf）
    es,_,_,aQ=_acc(g_,ph_)
    def gap(v_): t_,x_=_land(g_,ph_,a_,v_); return x_-(D_+(aQ@es)*t_*t_/2*move)
    c=np.sqrt(g_*D_); return brentq(gap,1e-6*c,1e3*c,xtol=1e-14*c,rtol=1e-14) if gap(1e3*c)>0 else np.inf
def _best(g_,D_,ph_,move=True):                # 角を端まで走査してから、いちばん小さい所のまわりで詰める。(最小の速さ, その角)
    A=np.linspace(1e-3,np.pi/2-1e-3,240); V=[_hit(g_,D_,ph_,a_,move) for a_ in A]; i=int(np.argmin(V)); assert 0<i<len(A)-1
    r=minimize_scalar(lambda a_:_hit(g_,D_,ph_,a_,move),bounds=(A[i-1],A[i+1]),method='bounded',options=dict(xatol=1e-10)); assert r.fun<=min(V)+1e-12
    return r.fun,r.x
def _pt(g_,D_,ph_): v_,a_=_best(g_,D_,ph_); return _land(g_,ph_,a_,v_)[1],np.cos(ph_+a_)                   # 衝突点と、P の初速度の水平成分の符号
_sets=[dict(g=9.8,D=1.7,phi=.43,alpha=.62),dict(g=3.7,D=.83,phi=1.12,alpha=1.21)]
_a=lambda s:(s['g'],s['D'],s['phi'])
check(__file__, [('1','大きさ',lambda s:np.linalg.norm(_acc(s['g'],s['phi'])[2]-_acc(s['g'],s['phi'])[3])),('2','v^2',lambda s:_hit(*_a(s),s['alpha'])**2),
                 ('3','v_1',lambda s:_best(*_a(s))[0]),('3','v_1/v_2',lambda s:_best(*_a(s))[0]/_best(*_a(s),False)[0]),('4','O からの距離（上向きを正）',lambda s:_pt(*_a(s))[0])], vals=_sets)
_tex=[]
for s_ in _sets:
    g_,D_,p_=_a(s_); a_=s_['alpha']; v_=_hit(g_,D_,p_,a_); es,en,G,aQ=_acc(g_,p_); w=G-aQ
    assert abs(w@es)<1e-12*g_ and w@en<0                                       # (1) 斜面に垂直で、斜面に向かう
    t_=_land(g_,p_,a_,v_)[0]; u=v_*np.array([np.cos(p_+a_),np.sin(p_+a_)]); T_=np.linspace(0,t_,2001)[1:-1,None]
    S=solve_ivp(lambda t,y:[*y[2:4],*G,*y[6:8],*aQ],[0,t_],[0,0,*u,*(D_*es),0,0],rtol=1e-11,atol=1e-12).y[:,-1]; assert np.hypot(S[0]-S[4],S[1]-S[5])<1e-8*D_   # 数値積分でも当たる
    assert np.all(((u*T_+G*T_**2/2)*en).sum(1)>0)                                      # (2) 衝突まで斜面に触れない
    _tex+=[('2 t1',t_,2*v_*np.sin(a_)/(g_*np.cos(p_)),1e-6),('3 v2（解説）',_best(g_,D_,p_,False)[0],np.sqrt(g_*D_*(1+np.sin(p_))),1e-6),('3 v1 の角（解説）',_best(g_,D_,p_)[1],np.pi/4,1e-6)]
    assert _best(g_,D_,p_)[0]<_best(g_,D_,p_,False)[0]
_ph=np.linspace(.02,np.pi/2-.02,40); _P=[_pt(9.8,1.,p_) for p_ in _ph]           # (4) φ を端まで走査：O より下になる範囲は1つで、そこでは必ず Q と反対の向きに投げている
assert [x_<0 for x_,_ in _P]==[p_>np.pi/4 for p_ in _ph] and all((x_<0)==(c_<0) for x_,c_ in _P)
_tex.append(('4 φ の境目',brentq(lambda p_:_pt(9.8,1.,p_)[0],.5,1.1,xtol=1e-9),np.pi/4,1e-6))
for _n,_p,_q,_e in _tex: assert abs(_p-_q)<=_e*abs(_q),(_n,_p,_q)
print('PHY-KIN-001：記述の式・数値',len(_tex),'個と一致')

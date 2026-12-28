# S0514-1 verification: charged particle, B into page in x>0, E along x
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,q,B,v,L,x=sp.symbols('m q B v L x',positive=True)
# (2) v_x=v const -> v_y=qBx/m, E=v_y B
E_x=q*B**2*x/m; y_x=sp.integrate(q*B*x/(m*v),(x,0,x)); print('E(x)=',E_x,' y(x)=',y_x)
# (3) work
WE=sp.Rational(1,2)*m*(q*B*L/m)**2; print('W_E=',sp.simplify(WE))
WBx=sp.integrate(-q*(q*B*x/m)*B,(x,0,L)); WBy=q*v*B*y_x.subs(x,L); print('W_Bx=',WBx,' W_By=',sp.simplify(WBy))
# (4) analytic predictions
b=m*v/(q*B)
xmax=sp.sqrt(L**2+b**2); yexit=q*B*L**2/(2*m*v)+b+sp.sqrt(L**2+b**2)
vals={m:1.0,q:1.0,B:2.0,v:1.0,L:0.8}
print('pred xmax',float(xmax.subs(vals)),' yexit',float(yexit.subs(vals)))
mn,qn,Bn,vn,Ln=1.0,1.0,2.0,1.0,0.8
def rhs(t,s,on):
    X,Y,VX,VY=s
    Ef=qn*Bn**2*X/mn if on else 0.0   # field schedule realising v_x = v
    ax=(qn*Ef - qn*VY*Bn)/mn
    ay=(qn*VX*Bn)/mn
    return [VX,VY,ax,ay]
evL=lambda t,s,on: s[0]-Ln; evL.terminal=True; evL.direction=1
s1=solve_ivp(rhs,[0,10],[0,0,vn,0],args=(True,),events=evL,rtol=1e-11,atol=1e-12,dense_output=True)
sL=s1.y_events[0][0]; print('state at x=L',sL,' vx stays', s1.y[2].min(), s1.y[2].max())
ev0=lambda t,s,on: s[0]; ev0.terminal=True; ev0.direction=-1
s2=solve_ivp(rhs,[0,50],sL,args=(False,),events=ev0,rtol=1e-11,atol=1e-12,max_step=1e-3)
print('numeric xmax',s2.y[0].max(),' exit state',s2.y_events[0][0])
# general E(t) check of invariant v_y - qBx/m = 0
def rhs2(t,s):
    X,Y,VX,VY=s; Ef=3*np.sin(5*t)+1.5
    return [VX,VY,(qn*Ef-qn*VY*Bn)/mn,qn*VX*Bn/mn]
s3=solve_ivp(rhs2,[0,0.6],[0,0,vn,0],rtol=1e-11,atol=1e-12)
print('invariant max dev',np.max(np.abs(s3.y[3]-qn*Bn*s3.y[0]/mn)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_Es,_vx,_vy=sp.symbols('E_s v_xs v_ys',real=True); _T=sp.symbols('_T',positive=True)
_FB=q*sp.Matrix([_vx,_vy,0]).cross(sp.Matrix([0,0,-B]))                              # 磁場は紙面の表→裏（-z）
_vyx=sp.integrate(_FB[1].subs(_vx,v)/m,(_T,0,x/v))                                   # vx=v, x=vt のときの vy
_Eq=sp.solve(sp.Eq(q*_Es+_FB[0].subs(_vy,_vyx),0),_Es)[0]                            # ax=0
_yq=sp.integrate(_vyx/v,(x,0,x)); _yL=_yq.subs(x,L)
_WE=sp.integrate(q*_Eq,(x,0,L)); _Wx=sp.integrate(_FB[0].subs(_vy,_vyx),(x,0,L)); _Wy=sp.integrate(_FB[1].subs(_vx,v)*_vyx/v,(x,0,L))   # 力×変位（dy=vy/v dx）
_vL=sp.Matrix([v,_vyx.subs(x,L),0]); _a=_FB.subs({_vx:_vL[0],_vy:_vL[1]})/m           # 電場を切った後の加速度
_cen=sp.simplify(sp.Matrix([L,_yL,0])+_a*_vL.dot(_vL)/_a.dot(_a)); _rad=sp.sqrt(sp.simplify(_vL.dot(_vL)**2/_a.dot(_a)))    # 円の中心と半径
assert sp.simplify(_cen[0])==0 and sp.simplify(_WE+_Wx+_Wy-(m*_vL.dot(_vL)/2-m*v**2/2))==0
_vals=[{m:.7,q:1.3,B:2.1,v:1.7,L:.9,x:.35}, {m:1.9,q:.8,B:1.4,v:.6,L:2.3,x:1.6}]
check(__file__, [('2','E',_Eq), ('2','y',_yq), ('3','W_E',_WE), ('3','W_x',_Wx), ('3','W_y',_Wy), ('4','x_max',_cen[0]+_rad), ('4','y_out',_cen[1]+_rad)], vals=_vals)
def _fly(s,field,stop):                   # 電場 field(t,x,vy) をかけ、stop(t,x)=0 で切る。4番目以降は仕事 WE,Wx,Wy
    _w=s[q]*s[B]/s[m]
    def _f(tt,z,on):
        _Ex=field(tt,z[0],z[3]) if on else 0.; _fx,_fy=-s[q]*z[3]*s[B],s[q]*z[2]*s[B]
        return [z[2],z[3],(s[q]*_Ex+_fx)/s[m],_fy/s[m],s[q]*_Ex*z[2],_fx*z[2],_fy*z[3]]
    _e1=lambda tt,z,on: stop(tt,z[0]); _e1.terminal=True
    _e2=lambda tt,z,on: z[0]; _e2.terminal=True; _e2.direction=-1
    _e3=lambda tt,z,on: z[2]; _e3.direction=-1
    _k=dict(rtol=1e-11,atol=1e-13)
    _p1=solve_ivp(_f,[0,50/_w],[0,0,s[v],0,0,0,0],args=(True,),events=_e1,**_k); _zP=_p1.y_events[0][0]
    _p2=solve_ivp(_f,[0,50/_w],_zP,args=(False,),events=[_e2,_e3],**_k)
    return _p1,_zP,_p2.y_events[1][0],_p2.y_events[0][0]
for _s in _vals:
    _p1,_zP,_zm,_zo=_fly(_s,lambda tt,X,VY: VY*_s[B],lambda tt,X: X-_s[L])            # vx を v に保つ電場は E=vy B
    assert np.ptp(_p1.y[2])<1e-9 and _ok(_zP[1],_yL.subs(_s)) and all(_ok(_zP[4+_i],_W.subs(_s)) for _i,_W in enumerate((_WE,_Wx,_Wy)))
    assert _ok(_zm[0],_rad.subs(_s)) and _ok(_zo[1],(_cen[1]+_rad).subs(_s)) and _zo[2]<0 and abs(_zo[3])<1e-8      # 出る向きは -x
    # でたらめに変えた電場でも vy=(qB/m)x、切った後は境界に垂直に出る
    _w=_s[q]*_s[B]/_s[m]; _p1,_zP,_zm,_zo=_fly(_s,lambda tt,X,VY: _s[v]*_s[B]*(1.5+2*np.sin(5*_w*tt)),lambda tt,X: _w*tt-1.3)
    assert _p1.y[0][1:].min()>0 and np.allclose(_p1.y[3],_w*_p1.y[0],atol=1e-9) and _zo[2]<0 and abs(_zo[3])<1e-8
assert abs(s2.y[0].max()-float(xmax.subs(vals)))<1e-6 and abs(s2.y_events[0][0][1]-float(yexit.subs(vals)))<1e-8

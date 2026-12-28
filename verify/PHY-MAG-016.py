# K20261-1: neutral ball from free wedge merges with gyrating charge
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,g,h,v,u,V,R=sp.symbols('m M g h v u V R',positive=True)
s=sp.solve([sp.Eq(m*v-M*u,0),sp.Eq(m*v**2/2+M*u**2/2,m*g*h)],[v,u],dict=True)[0]
print('(1) v=',sp.simplify(s[v]))
# merged velocity (x, right +): A +v, C -V
vF=(m*v-m*V)/(2*m); print('(2) vF=',sp.simplify(vF))
q,B=sp.symbols('q B',positive=True)
RF=sp.simplify(2*m*sp.Abs(vF)/(q*B)).subs(q*B,m*V/R); print('    R_F=',sp.simplify(2*m*sp.Abs(vF)/(q*B)),'with qB=mV/R ->',sp.simplify(RF))
for vv in (V/2,3*V/2):
    hh=sp.solve(sp.Eq(s[v],vv),h)[0]; print('(3) v=',vv,' h=',sp.simplify(hh))
# (4) energy fraction for v=V/2
KEb=m*(V/2)**2/2+m*V**2/2; KEa=2*m*(V/4)**2/2; print('(4) KE after/before =',sp.simplify(KEa/KEb))
# numeric: Lorentz force integration of F, units m=1,q=1,B=1,V=1 -> R=1, O at (0,1), P at origin
def run(vA):
    vx=(vA-1.0)/2; mF=2.0; qF=1.0; Bz=1.0
    f=lambda t,y:[y[2],y[3],qF*(y[3]*Bz)/mF,qF*(-y[2]*Bz)/mF]
    sol=solve_ivp(f,[0,4*np.pi],[0,0,vx,0],rtol=1e-11,atol=1e-12,dense_output=True)
    ts=np.linspace(0,4*np.pi,200001); Y=sol.sol(ts)
    dO=np.hypot(Y[0],Y[1]-1.0); i=np.argmin(dO)
    return Y, ts[i], dO[i]
Y,tO,dmin=run(0.5)
print('    v=V/2: closest approach to O =',dmin,' at t=',tO,' (2πR/V=',2*np.pi,')', ' ymin,ymax=',Y[1].min(),Y[1].max())
Y2,_,d2=run(1.5); print('    v=3V/2: y range',Y2[1].min(),Y2[1].max(),' x range',Y2[0].min(),Y2[0].max())
# check C's original sense: q>0, B up, velocity -x at P(0,0) -> force direction
vC=np.array([-1,0,0]); Bv=np.array([0,0,1]); print('    force on C at P:',np.cross(vC,Bv),'(+y: toward O, ok)')
# rotation sense of F (v=V/2): angular momentum about its centre (0,0.5)
x,y=Y[0][1000],Y[1][1000]; 

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_vh=s[v]                                            # 水平方向の運動量保存と力学的エネルギー保存の解
_qB=sp.solve(sp.Eq(m*V**2/R,V*q*B),B)[0]*q          # C の円運動から qB
_vals=[{m:.7,M:1.9,g:9.8,h:.63,V:2.7,R:1.3},{m:1.6,M:2.3,g:9.8,h:1.7,V:6.1,R:.57}]
for _s in _vals: _s[v]=float(_vh.subs(_s))          # v<V の組と v>V の組を1つずつ
assert {_s[v]>_s[V] for _s in _vals}=={True,False}
_vx=sp.symbols('vx',real=True); _vFx=sp.solve(sp.Eq(m*v+m*(-V),2*m*_vx),_vx)[0]
_RF=2*m*sp.Abs(_vFx)/_qB
def _orbit(vx,ms,qBn):                              # P=(0,0) から速度 (vx,0)。力 q v×B（B は +z）の向きに中心
    F=qBn*np.cross([vx,0,0],[0,0,1.])[:2]; c=F/np.linalg.norm(F)*ms*vx**2/np.linalg.norm(F)
    return c, np.cross([*(-c),0],[vx,0,0])[2]       # 中心、回転の向き（負なら時計回り）
_tex=[]; _hs=[]; _KE=[]; _tm=[]
for _s in _vals:
    _qBn=float(_qB.subs(_s)); _mn,_Vn,_Rn=_s[m],_s[V],_s[R]
    _cc=[(vx,*_orbit(vx,_mn,_qBn)) for vx in (-_Vn,_Vn)]
    assert np.allclose(_cc[0][1],[0,_Rn]) and _cc[0][2]<0 and np.allclose(_cc[1][1],[0,-_Rn])    # O が +y 側になるのは -x 向き＝時計回りだけ
    _vf=lambda hh: float(_vFx.subs(v,_vh).subs({**_s,h:hh}|{v:0}))
    _rr=lambda hh: 2*_mn*abs(_vf(hh))/_qBn-_Rn/2
    _hc=_Vn**2/(2*9.8)*(1+_mn/_s[M]); _g=np.linspace(1e-4,12,1500)*_hc; _y=np.array([_rr(c) for c in _g]); _i=np.flatnonzero(_y[:-1]*_y[1:]<0)
    assert len(_i)==2 and _y[-1]>0                  # h は2つだけ（R_F は v>V で増え続ける）
    _h2=[brentq(_rr,_g[j],_g[j+1],xtol=1e-15) for j in _i]; _hs.append(_h2)
    for _hh,_yc,_thru in zip(_h2,(.5,-.5),(True,False)):
        _vfn=_vf(_hh); _c,_sg=_orbit(_vfn,2*_mn,_qBn); assert _sg<0 and abs(_c[0])<1e-12       # F はどちらも時計回り
        _tex.append(('(3) 中心のy座標',_c[1],_yc*_Rn))
        _T=2*np.pi*2*_mn/_qBn
        _o=solve_ivp(lambda t,y:[y[2],y[3],*(_qBn*np.cross([y[2],y[3],0],[0,0,1.])[:2]/(2*_mn))],[0,_T],[0,0,_vfn,0],rtol=1e-11,atol=1e-13,dense_output=True)
        _t=np.linspace(0,_T,40001); _d=np.hypot(_o.sol(_t)[0],_o.sol(_t)[1]-_Rn); assert (_d.min()<1e-6*_Rn)==_thru
        if _thru:
            _vA=float(_vh.subs({**_s,h:_hh})); _tm.append(_t[np.argmin(_d)]); _KE.append((2*_mn*_vfn**2)/(_mn*_vA**2+_mn*_Vn**2))
_at=lambda L_: (lambda s: L_[_vals.index(s)])
check(__file__, [('1','v',_vh), ('2','Fの速度のx成分',_vFx), ('2','R_F',_RF), ('3','h',[lambda s:_hs[_vals.index(s)][0],lambda s:_hs[_vals.index(s)][1]]),
                 ('4','運動エネルギーの倍率',_at(_KE)), ('4','時間',_at(_tm))], vals=_vals)
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a), _n
# (1) 曲がった斜面 y=h(1-ξ/l)^2 をすべる運動を、台と A の運動方程式（垂直抗力つき）で数値積分
for _s in _vals:
    _mn,_Mn,_hn,_l=_s[m],_s[M],_s[h],1.4
    def _rhs(t,Y):                                  # Y=[ξ, ξ', 台の速度]。ξ は台から見た A の水平位置
        y1,y2=-2*_hn/_l*(1-Y[0]/_l),2*_hn/_l**2
        lam=(9.8+y2*Y[1]**2)/(1/_mn+y1**2*(1/_mn+1/_Mn)); ax,AX=-lam*y1/_mn,lam*y1/_Mn; return [Y[1],ax-AX,AX]
    _ev=lambda t,Y:Y[0]-_l; _ev.terminal=True
    _o=solve_ivp(_rhs,[0,30],[0,0,0],events=_ev,rtol=1e-10,atol=1e-12); _e=_o.y_events[0][0]; assert abs((_e[1]+_e[2])/_s[v]-1)<1e-7
print('PHY-MAG-016：記述欄の式 2 個と一致')

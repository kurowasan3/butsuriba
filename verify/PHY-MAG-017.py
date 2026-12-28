# J046-1: charged bead on smooth horizontal cylinder in axial magnetic field
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
u,b,c=sp.symbols('u beta c',positive=True)
# units: v = u*sqrt(g r), beta = qB/m*sqrt(r/g); cos(theta)=1-u^2/2 (energy, Lorentz does no work)
# inward Lorentz (case odot): N/(mg) = cos + beta*u - u^2
Nin = (1-u**2/2) + b*u - u**2
Nout= (1-u**2/2) - b*u - u**2
sin_=sp.solve(sp.Eq(Nin,0),u); sout=sp.solve(sp.Eq(Nout,0),u)
print('u_leave in :',sin_,' out:',sout)
# critical beta: u=2 (bottom)
print('beta_c:',sp.solve(sp.Eq(Nin.subs(u,2),0),b))
for bb,lab in [(sp.Rational(1,2),'in'),]:
    uu=[s for s in sp.solve(Nin.subs(b,bb),u) if s>0][0]; print(lab,'u=',uu,'cos=',sp.nsimplify(1-uu**2/2))
uu=[s for s in sp.solve(Nout.subs(b,sp.Rational(1,2)),u) if s>0][0]; print('out u=',uu,'cos=',sp.nsimplify(1-uu**2/2))
# N(theta) general symbolic
th,g,r,m,q,B=sp.symbols('theta g r m q B',positive=True)
v=sp.sqrt(2*g*r*(1-sp.cos(th)))
print('N_in =',sp.simplify(m*g*sp.cos(th)+q*B*v-m*v**2/r))
# numeric: integrate full 2D motion (constrained until N=0) beta=0.5 inward
g_=9.8;r_=1.0;m_=1.0
for sgn,beta,expect in [(+1,0.5,0.5),(-1,0.5,7/9)]:
    qB=beta*m_*np.sqrt(g_/r_)
    # constrained: theta'' = g/r sin(theta)
    def f(t,y): return [y[1], g_/r_*np.sin(y[0])]
    def ev(t,y):
        v=r_*y[1]; return m_*g_*np.cos(y[0])+sgn*qB*v-m_*v**2/r_
    ev.terminal=True; ev.direction=-1
    s=solve_ivp(f,[0,20],[1e-6,0],events=ev,rtol=1e-11,atol=1e-13)
    tl,yl=s.t_events[0][0],s.y_events[0][0]
    print('numeric cos at leave',np.cos(yl[0]),'expected',expect)
    # free flight after leaving: check radius increases
    x=r_*np.sin(yl[0]); y=r_*np.cos(yl[0]); vx=r_*yl[1]*np.cos(yl[0]); vy=-r_*yl[1]*np.sin(yl[0])
    # B along z: odot => +z ; force q v x B ; sgn=+1 inward for clockwise motion requires B=+z
    Bz = qB if sgn>0 else -qB
    def h(t,Y): return [Y[2],Y[3], Y[3]*Bz/m_, -Y[2]*Bz/m_-g_]
    s2=solve_ivp(h,[0,0.3],[x,y,vx,vy],max_step=1e-3,rtol=1e-10)
    rr=np.hypot(s2.y[0],s2.y[1]); print('  min radius after leaving - r =',rr[1:].min()-r_)
# beta>5/2: N>0 all the way
bb=2.6; uu=np.linspace(0,2,2001); print('beta=2.6 min N/mg:',min(1-uu**2/2+bb*uu-uu**2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_v,_N=sp.symbols('v N',positive=True)
_vq=sp.solve(sp.Eq(m*_v**2/2,m*g*r*(1-sp.cos(th))),_v)[0]
_er,_et=sp.Matrix([sp.sin(th),sp.cos(th),0]),sp.Matrix([sp.cos(th),-sp.sin(th),0])       # 図の座標（右 x、上 y、手前 z）の動径・進む向き
def _Nof(sgn):                                      # sgn=+1 が ⊙（+z）。中心向きの運動方程式
    F=q*(_v*_et).cross(sp.Matrix([0,0,sgn*B]))+sp.Matrix([0,-m*g,0])+_N*_er
    return sp.simplify(sp.solve(sp.Eq(-F.dot(_er),m*_v**2/r),_N)[0]).subs(_v,_vq)
_Ni,_No=_Nof(1),_Nof(-1)
_vals=[{m:.7,g:9.8,r:.43,q:1.3,B:.9,th:.8},{m:1.9,g:9.8,r:1.6,q:.6,B:2.7,th:1.7}]
def _leave(Nf,s,Bn):                                # θ=0 から走査して、はじめて N=0 になる角（なければ None）
    f=sp.lambdify(th,Nf.subs({**{c:s[c] for c in (m,g,r,q)},B:Bn})); t=np.linspace(0,np.pi,20001); y=f(t)
    i=np.flatnonzero(y<=0); return brentq(f,t[i[0]-1],t[i[0]],xtol=1e-14) if len(i) else None
_c1,_c2,_tex=[],[],[]
for _s in _vals:
    _b0=_s[m]/_s[q]*np.sqrt(_s[g]/_s[r])
    _t1,_t2,_t0=_leave(_Ni,_s,_b0/2),_leave(_No,_s,_b0/2),_leave(_Ni,_s,0); _c1.append(np.cos(_t1)); _c2.append(np.cos(_t2)); assert _t2<_t0<_t1
    _lo,_hi=0.,20*_b0                               # (5) 最下点まで N>0 となる B の下限
    _ok5=[_leave(_Ni,_s,c*_b0) is None for c in np.linspace(.013,20,300)]; assert _ok5==sorted(_ok5) and not _ok5[0] and _ok5[-1]
    for _ in range(50): _c=(_lo+_hi)/2; _lo,_hi=(_lo,_c) if _leave(_Ni,_s,_c) is None else (_c,_hi)
    _tex+=[('(4) cosθ0',np.cos(_t0),2/3), ('(5) Bの下限',_hi,5*_s[m]/(2*_s[q])*np.sqrt(_s[g]/_s[r]))]
check(__file__, [('1','v',_vq), ('2','N',_Ni), ('3','cosθ_1',lambda s:_c1[_vals.index(s)]), ('4','cosθ_2',lambda s:_c2[_vals.index(s)])], vals=_vals)
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a), _n
# 面を硬いばね（外向きの力だけ）に置きかえた2次元の運動方程式で、離れる角を直接確かめる（ばねの縮みと振動で、離れる所の cos は 0.01 以下ずれる）
for _sg,_be,_want in ((1,.5,1/2),(-1,.5,7/9),(1,0,2/3),(1,2.4,None),(1,2.6,'離れない')):
    _K=1e6
    def _rhs(t,Y):
        R_=np.hypot(Y[0],Y[1]); n=Y[:2]/R_; Fb=_sg*_be*np.cross([Y[2],Y[3],0],[0,0,1.])[:2]
        return [Y[2],Y[3],*(Fb+np.array([0,-1.])+_K*max(0,1-R_)*n)]
    _off=lambda t,Y: 1-np.hypot(Y[0],Y[1]); _off.terminal=True; _off.direction=-1
    _bot=lambda t,Y: Y[0]+1e-9; _bot.terminal=True; _bot.direction=-1
    _a0=.02; _R1=1-1/_K; _sp0=np.sqrt(2*(1-np.cos(_a0)))
    _o=solve_ivp(_rhs,[0,60],[_R1*np.sin(_a0),_R1*np.cos(_a0),_sp0*np.cos(_a0),-_sp0*np.sin(_a0)],method='DOP853',events=[_off,_bot],rtol=1e-9,atol=1e-12)
    if _want=='離れない': assert len(_o.t_events[1]) and not len(_o.t_events[0])
    else:
        assert len(_o.t_events[0]), (_sg,_be); _e=_o.y_events[0][0]
        if _want: assert abs(_e[1]/np.hypot(_e[0],_e[1])-_want)<1.3e-2, (_sg,_be,_e[1])
print('PHY-MAG-017：記述欄の式 2 個と一致')

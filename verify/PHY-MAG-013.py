# T20162-1: charged particle in B (into page) + rotating/oscillating E + drag
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
q,m,B,k,E,w=sp.symbols('q m B k E omega',positive=True)
# complex steady state ccw: (k + i(m w - qB)) W = qE
W=q*E/(k+sp.I*(m*w-q*B))
P=sp.simplify(sp.re(q*E*sp.conjugate(W)))
print('P ccw',P)
sol=sp.solve(sp.Eq(P,q**2*E**2/(2*k)),w); print('half power',sol, ' sum',sp.simplify(sum(sol)))
Wc=q*E/(k-sp.I*(m*w+q*B)); Pc=sp.simplify(sp.re(q*E*sp.conjugate(Wc))); print('P cw',Pc)
print('ratio at w0',sp.simplify(Pc.subs(w,q*B/m)/(q**2*E**2/k)))
E0=sp.symbols('E0',positive=True)
Plin=(P+Pc).subs(E,E0/2).subs(w,q*B/m); print('P lin at w0',sp.simplify(Plin))
# numeric
qq,mm,BB,kk=1.0,1.0,2.0,0.3; w0=qq*BB/mm
def run(Efun,ww,T=200):
    def f(t,y):
        x,yy,vx,vy=y; Ex,Ey=Efun(t)
        # v x B with B=(0,0,-BB): (-BB*vy, BB*vx)
        ax=(qq*Ex+qq*(-BB*vy)-kk*vx)/mm; ay=(qq*Ey+qq*(BB*vx)-kk*vy)/mm
        return [vx,vy,ax,ay]
    s=solve_ivp(f,[0,T],[0,0,0,0],rtol=1e-9,atol=1e-11,dense_output=True,max_step=0.05)
    ts=np.linspace(T-20*2*np.pi/ww,T,20000); Y=s.sol(ts)
    Ex,Ey=Efun(ts); Pw=qq*(Ex*Y[2]+Ey*Y[3]); return Pw.mean(), np.hypot(Y[2],Y[3]).mean()
EE=0.5
for ww in [w0, w0-kk/mm, w0+kk/mm, 1.3]:
    p,v=run(lambda t:(EE*np.cos(ww*t),EE*np.sin(ww*t)),ww)
    print('ccw w=',ww,' num P',p,' th',float(P.subs({q:qq,m:mm,B:BB,k:kk,E:EE,w:ww})))
p,_=run(lambda t:(EE*np.cos(w0*t),-EE*np.sin(w0*t)),w0); print('cw at w0 num',p,' th',float(Pc.subs({q:qq,m:mm,B:BB,k:kk,E:EE,w:w0})))
p,_=run(lambda t:(EE*np.cos(w0*t),0*t),w0); print('linear at w0 num',p,' th',float(Plin.subs({q:qq,m:mm,B:BB,k:kk,E0:EE})))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_v,_ex,_ey=sp.symbols('v ex ey',real=True)
# 円の右端の点で、m a = q(E+v×B) - k v を成分で書く。B=(0,0,-B)（紙面の表から裏）、中心は -x 側
def _steady(s):                                     # s=+1 反時計回り（速度 +y）、-1 時計回り（速度 -y）
    vv=sp.Matrix([0,s*_v,0]); a=sp.Matrix([-_v*w,0,0]); Ev=sp.Matrix([_ex,_ey,0])
    eq=m*a-q*(Ev+vv.cross(sp.Matrix([0,0,-B])))+k*vv
    e=sp.solve([eq[0],eq[1]],[_ex,_ey],dict=True)[0]              # その運動に必要な電場（v に比例）
    sp_=E/sp.sqrt(sp.expand((e[_ex]**2+e[_ey]**2)/_v**2))         # |E| から速さ
    para,inn=s*e[_ey],-e[_ex]                                     # 電場の速度方向・中心向きの成分
    return sp_, sp.simplify(inn/para), sp.simplify((q*Ev.subs(e).dot(vv)).subs(_v,sp_)), para, inn, vv
_sp,_tan,_P,_para,_inn,_=_steady(+1); _spc,_tanc,_Pc,_,_,_=_steady(-1)
_w0=sp.solve(sp.Eq(sp.diff(_P,w),0),w); assert len(_w0)==1; _w0=_w0[0]; _P0=sp.simplify(_P.subs(w,_w0))
_pbar=(_P+_Pc).subs(E,E0/2).subs(w,_w0)             # 反対回りの2つの回転電場の和（下で数値積分とも比べる）
_x=sp.symbols('x',positive=True); _lim=sp.limit(sp.simplify((_pbar/_P0.subs(E,E0)).subs(k,_x*q*B)),_x,0)
_w1,_w2=sp.symbols('omega_1 omega_2',positive=True)
_vals=[{q:1.3,m:.7,B:1.9,k:.43,E:.83,E0:1.1,w:2.3},{q:.6,m:1.7,B:2.6,k:1.2,E:2.1,E0:.77,w:.71}]
for _s in _vals:                                    # 半値の角速度は P の曲線を数値で解いて求める
    _fP=sp.lambdify(w,(_P/_P0).subs({c:n for c,n in _s.items() if c!=w})-sp.Rational(1,2)); _c=float(_w0.subs(_s)); _g=np.linspace(1e-6,20*_c,200001); _y=_fP(_g)
    _i=np.flatnonzero(_y[:-1]*_y[1:]<0); assert len(_i)==2 and abs(_g[np.argmax(_y)]-_c)<2e-4*_c
    _s[_w1],_s[_w2]=[brentq(_fP,_g[j],_g[j+1],xtol=1e-14) for j in _i]; assert abs(_s[_w1]+_s[_w2]-2*_c)<1e-9*_c
check(__file__, [('1','v',_sp), ('1','tanδ',_tan), ('2','P',_P), ('2','ω_0',_w0), ('2','P_0',_P0), ('3','q/m',q/m), ('3','k/m',k/m), ('4',"P'",_Pc), ('5',1,_lim)], vals=_vals)
_tex=[]
for _s in _vals:
    _n=lambda e: float(sp.sympify(e).subs(_v,_sp).subs(_s))
    _qE,_vn,_dl=_s[q]*_s[E],_n(_sp),float(sp.atan(_tan).subs(_s)); _qB=_s[q]*_s[B]; _kk=_s[k]
    _tex+=[('(1) 速度方向',_n(q*_para),_kk*_vn), ('(1) 速度方向 qEcosδ',_n(q*_para),_qE*np.cos(_dl)),
           ('(1) 中心方向',_s[m]*_vn*_s[w],_vn*_qB+_qE*np.sin(_dl)), ('(3) ω1',_s[_w1],_qB/_s[m]-_kk/_s[m]), ('(3) ω2',_s[_w2],_qB/_s[m]+_kk/_s[m]),
           ("(4) P'/P0",_n((_Pc/_P0).subs(w,_w0)),_kk**2/(_kk**2+4*_qB**2)),
           ('(5) Pの平均',_n(_pbar),_s[q]**2*_s[E0]**2/(4*_kk)*(1+_kk**2/(_kk**2+4*_qB**2)))]
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a), _n
# 運動方程式の数値積分（静止から始めて定常になった後の平均）
def _run(Ef,ww):
    T0=int(np.ceil(70*ww/(2*np.pi)))*2*np.pi/ww; T1=T0+2*2*np.pi/ww
    s=solve_ivp(lambda t,u:(qq*np.cross([u[0],u[1],0],[0,0,-BB])[:2]+qq*np.array(Ef(t))-kk*u)/mm,[0,T1],[0,0],method='DOP853',rtol=1e-10,atol=1e-12,dense_output=True)
    t=np.linspace(T0,T1,2001)[:-1]; V=s.sol(t); e=np.array([np.broadcast_to(c,t.shape) for c in Ef(t)])
    return (qq*(e*V).sum(0)).mean(), np.hypot(*V).mean(), np.angle((e[0]+1j*e[1])/(V[0]+1j*V[1])).mean()
_nv={q:qq,m:mm,B:BB,k:kk,E:EE,E0:EE}
for _ww in (1.3,w0,2.6):
    _p,_sv,_da=_run(lambda t:(EE*np.cos(_ww*t),EE*np.sin(_ww*t)),_ww); _u={**_nv,w:_ww}
    assert abs(_p/float(_P.subs(_u))-1)<1e-6 and abs(_sv/float(_sp.subs(_u))-1)<1e-6 and abs(np.tan(_da)-float(_tan.subs(_u)))<1e-6
    _p,_,_=_run(lambda t:(EE*np.cos(_ww*t),-EE*np.sin(_ww*t)),_ww); assert abs(_p/float(_Pc.subs(_u))-1)<1e-6
_p,_,_=_run(lambda t:(EE*np.cos(w0*t),0*t),w0); assert abs(_p/float(_pbar.subs(_nv))-1)<1e-6
print('PHY-MAG-013：記述欄の式',len(_tex)//2,'個と一致')

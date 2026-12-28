# O20203-1 : tilted-beam Michelson fringes, moving mirror, Doppler beat, differential arm change
import sympy as sp, numpy as np
x,t,lam,th,E0,u,c,dl=sp.symbols('x t lambda theta E_0 u c delta',positive=True)
w=2*sp.pi*c/lam
# fields at screen (y=0). Y: path lY ; X: path lY + D + x sin(theta)
D=sp.symbols('D',real=True)
EY=E0*sp.sin(w*t)
EX=E0*sp.sin(w*t-2*sp.pi*(D+x*sp.sin(th))/lam)
# time average over one optical period
T=lam/c
I=sp.simplify(sp.integrate(sp.expand_trig((EX+EY)**2),(t,0,T))/T)
print('I =',sp.simplify(sp.trigsimp(I)))
# numeric check of I vs E0^2(1+cos(2pi(D+x sin)/lam))
f=sp.lambdify((x,D,lam,th,E0),I); g=lambda x_,D_,l_,t_,e_: e_**2*(1+np.cos(2*np.pi*(D_+x_*np.sin(t_))/l_))
print('num check',f(0.37e-3,0.11e-6,633e-9,2e-3,1.3),g(0.37e-3,0.11e-6,633e-9,2e-3,1.3))
# fringe spacing and motion: phase phi = 2pi(D + x sin th)/lam, D = 2 u t
phi=2*sp.pi*(2*u*t+x*sp.sin(th))/lam
xs=sp.solve(sp.Eq(phi,0),x)[0]; print('fringe velocity dx/dt =',sp.diff(xs,t))
print('frequency at fixed point =',sp.diff(phi,t)/(2*sp.pi))
# Doppler: receding mirror, exact relativistic-free (wave in vacuum, mirror speed u): f'' = f (c-u)/(c+u)
fr=c/lam; f2=fr*(c-u)/(c+u); beat=sp.series(fr-f2,u,0,2).removeO(); print('beat (1st order in u)=',sp.simplify(beat))
# GW: arm X +delta, Y -delta -> path difference change 4 delta ; fringe shift 4 delta/sin th ; fraction 4 delta/lam
h0,L=1.0e-21,4.0e3; dlt=h0*L/2
print('delta=',dlt,' shift fraction 4delta/lam=',4*dlt/1.064e-6, ' shift [m] for th=1e-3:',4*dlt/np.sin(1e-3))
# brute-force numerical: moving mirror, measure crossing rate of intensity maxima at x=0
lam_v=633e-9; u_v=1.0e-6; ts=np.linspace(0,200.0,2000001)
Iv=1+np.cos(2*np.pi*(2*u_v*ts)/lam_v)
nmax=np.sum((Iv[1:-1]>Iv[:-2])&(Iv[1:-1]>Iv[2:])); print('maxima per s',nmax/200.0,' 2u/lam=',2*u_v/lam_v)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
_I=I.subs(D,0)                                               # L_X=L_Y
_per=sp.solve(sp.Eq(2*sp.pi*x*sp.sin(th)/lam,2*sp.pi),x)[0]    # 位相差が 2π 変わる距離
_t1,_LX=sp.symbols('t1 L_X',positive=True)
_tr=sp.solve(sp.Eq(c*(t-_t1),_LX+u*_t1),_t1)[0]               # 時刻 t に H へ戻る光が鏡で反射した時刻
_te=_tr-(_LX+u*_tr)/c; _fd=fr*sp.simplify(sp.diff(_te,t))      # H を出た時刻。戻る光の振動数 f'=f dte/dt
_f1=sp.series(_fd,u,0,2).removeO()
_dph=lambda dD: sp.solve(sp.Eq(2*sp.pi*(dD+x*sp.sin(th))/lam,0),x)[0]      # 経路差が dD 増えたときの、もと x=0 の明線の位置
_vf=sp.diff(_dph(2*(_LX+u*t)-2*_LX),t)
_gw=sp.simplify(_dph(2*(_LX+dl)-2*(_LX-dl))/_per)              # 明線の間隔を単位とした移動
_num=_gw.subs({dl:sp.Rational(1,2)*1.0e-21*4.0e3,lam:1.1e-6}); print('倍率',_num)
check(__file__, [('2','速さ',sp.Abs(_vf)), ('4','倍率の数値',_sig(-_num,2)*1.)], vals=[{u:1.7,th:.31}, {u:.6,th:.12}])
_vs=[{x:.37,lam:.63,th:.21,E0:1.3,u:.017,c:3.1,dl:.09}, {x:1.9,lam:1.4,th:.34,E0:.7,u:.029,c:2.3,dl:.21}]
_tex=[('1 I',_I,E0**2*(1+sp.cos(2*sp.pi*x*sp.sin(th)/lam)),_vs), ('1 I cos2',_I,2*E0**2*sp.cos(sp.pi*x*sp.sin(th)/lam)**2,_vs), ('1 間隔',_per,lam/sp.sin(th),_vs),
      ('2 振動数',-_vf/_per,2*u/lam,_vs), ("3 f'",_f1,c/lam*(1-2*u/c),_vs), ('3 うなり',fr-_f1,2*u/lam,_vs), ('4 倍率',-_gw,4*dl/lam,_vs)]
_cmp(_tex)
assert all(float(_vf.subs(_s))<0 and float(_gw.subs(_s))<0 for _s in _vs)                  # x 軸の負の向き
_X=np.linspace(-1e-3,1e-3,200001); _pk=lambda D_: _X[np.argmax(np.where(abs(_X)<1.5e-4,f(_X,D_,633e-9,2e-3,1.3),0))]      # I(x) の山の位置を数値でさがす
assert abs(_pk(0))<2e-8 and _ok(_pk(50e-9),-50e-9/np.sin(2e-3),1e-3) and _ok(nmax/200.0,2*u_v/lam_v,3e-3)

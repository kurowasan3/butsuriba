# O20261-1 verification: spring + two fixed charges, switching sign of charges
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
a,g_,m,g,k,q,Q,L,x=sp.symbols('alpha gamma m g k q Q L x',positive=True)
# exact force from two charges -Q at (+-L,0) on q at (0,x): x-comp
Fc=-2*k*q*Q*x/(L**2+x**2)**sp.Rational(3,2)
print('linearized slope:',sp.series(Fc,x,0,2).removeO())
c1=-m*g/(a+g_); c2=-m*g/(a-g_)
# (2) stop condition: 2 c1 = c2
print('stop gamma:',sp.solve(sp.Eq(2*c1,c2),g_))
A2=sp.simplify(sp.Abs(2*c1-c2)); print('amp after switch at lowest:',sp.simplify(2*c1-c2))
# (3) switch at x1=c1 going down: speed v^2 = (a+g)/m * c1^2
v2=(a+g_)/m*c1**2
A=sp.sqrt((c1-c2)**2+v2*m/(a-g_))
low=sp.simplify(c2-A)
target=-m*g*((a+g_)+sp.sqrt(a**2+3*g_**2))/(a**2-g_**2)
print('lowest check diff:',sp.simplify((low-target).subs({a:1.3,g_:0.4,m:0.7,g:9.8})))
print('lowest at gamma=a/3:',sp.simplify(target.subs(g_,a/3)))
# numerical simulation with the linear model, alpha=1,m=1,g=1, gamma=1/3
al,mm,gg,ga=1.0,1.0,1.0,1/3
def rhs(sign):
    def f(t,y): return [y[1], (-(al+sign*ga)*y[0]-mm*gg)/mm]
    return f
X1=-mm*gg/(al+ga)
# phase1: from 0 at rest down to X1
ev=lambda t,y: y[0]-X1; ev.terminal=True; ev.direction=-1
s1=solve_ivp(rhs(+1),[0,50],[0,0],events=ev,rtol=1e-11,atol=1e-13)
t1=s1.t_events[0][0]; y1=s1.y_events[0][0]
ev2=lambda t,y: y[0]-X1; ev2.terminal=True; ev2.direction=1
s2=solve_ivp(rhs(-1),[0,50],y1,events=ev2,rtol=1e-11,atol=1e-13,max_step=1e-3)
t2=s2.t_events[0][0]; y2=s2.y_events[0][0]
print('numeric lowest:',s2.y[0].min(),' formula:',float(target.subs({a:al,g_:ga,m:mm,g:gg})))
s3=solve_ivp(rhs(+1),[0,50],y2,events=lambda t,y:y[1],rtol=1e-11,atol=1e-13)
t3=s3.t_events[0][0]; print('highest after return:',s3.y_events[0][0][0])
Tnum=t1+t2+t3
Tform=np.pi*np.sqrt(3*mm/(4*al))+(np.pi+2*np.arcsin(1/np.sqrt(3)))*np.sqrt(3*mm/(2*al))
print('period numeric',Tnum,' formula',Tform)
# stop case: switch at lowest point with gamma=a/3
ev3=lambda t,y:y[1]; ev3.terminal=True; ev3.direction=1
s=solve_ivp(rhs(+1),[1e-9,50],[0,-1e-12],events=ev3,rtol=1e-11,atol=1e-13)
yl=s.y_events[0][0]; print('lowest pos',yl[0],' c2=',-mm*gg/(al-ga))
s=solve_ivp(rhs(-1),[0,20],yl,rtol=1e-11,atol=1e-13); print('max drift after stop:',np.abs(s.y[0]-yl[0]).max())
# exact (nonlinear Coulomb) check with small amplitude: L large

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_xx=sp.symbols('_xx',real=True); _sl=sp.diff(Fc,x).subs(x,0)      # -Q のときの静電気力の傾き（+Q では符号が逆）
_G=sp.simplify(-_sl)                                         # γ を k,q,Q,L で
_F=lambda sg: -a*_xx-sg*_G*_xx-m*g                           # sg=+1：-Q，sg=-1：+Q
_vals=[{a:3.1,m:.7,g:9.8,k:2.3,q:.4,Q:.55,L:1.2}, {a:2.2,m:1.6,g:9.8,k:1.7,q:.9,Q:.61,L:1.1}]
for _s in _vals: _s[g_]=float(_G.subs(_s)); assert _s[g_]<_s[a]
assert (_vals[0][a]-3*_vals[0][g_])*(_vals[1][a]-3*_vals[1][g_])<0      # |α-3γ| の中の符号が違う2組
_cm,_cp=[sp.solve(_F(_i),_xx)[0] for _i in (1,-1)]; _wm,_wp=[sp.sqrt(-sp.diff(_F(_i),_xx)/m) for _i in (1,-1)]
_low=2*_cm                                                   # O で静かにはなした後の最下点
_Fs=sp.simplify(_F(-1).subs(_xx,_low)); _Qc=sp.solve(sp.numer(sp.together(_Fs)),Q)[0]      # 切り替えた直後の合力が 0 になる Q
_v2=_wm**2*_cm**2                                            # x_- を通過する速さの2乗（振幅 |x_-|）
_Ap=sp.sqrt((_cm-_cp)**2+_v2/_wp**2); _g3={Q:sp.solve(sp.Eq(_G,a/3),Q)[0]}
assert sp.simplify(_g3[Q]-_Qc)==0
_top=(_cm+sp.sqrt(_v2)/_wm).subs(_g3)                        # +Q の間もエネルギー保存：同じ x_- を同じ速さで上向きに通る
_Tp=(sp.pi/2/_wm+(2*sp.pi-2*sp.acos((_cm-_cp)/_Ap))/_wp+sp.pi/2/_wm).subs(_g3)
check(__file__, [('2','(a) 振幅',sp.Abs(_low-_cp)), ('2','(c) Q',_Qc), ('3','(a) 最下点の位置',(_cp-_Ap).subs(_g3)), ('3','(b) 最高点の位置',_top), ('3','(c) T',_Tp)], vals=_vals)
_tex=[('1 F-',_F(1).subs(_xx,.37),-(a+g_)*.37-m*g), ('1 F+',_F(-1).subs(_xx,.37),-(a-g_)*.37-m*g), ('1 x-',_cm,-m*g/(a+g_)), ('1 x+',_cp,-m*g/(a-g_)),
      ('1 w-',_wm,sp.sqrt((a+g_)/m)), ('1 w+',_wp,sp.sqrt((a-g_)/m)), ('2b 境目',_Qc,a*L**3/(6*k*q))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals: _qc=float(_Qc.subs(_s)); assert _Fs.subs({**_s,Q:.97*_qc})>0>_Fs.subs({**_s,Q:1.03*_qc})      # Q が小さいとき上向き
_nv={a:al,m:mm,g:gg,k:1,q:1,L:1}
_numc=[('最下点',s2.y[0].min(),(_cp-_Ap).subs(_g3).subs(_nv),1e-6), ('T',Tnum,_Tp.subs(_nv),1e-6), ('静止の位置',yl[0],_cp.subs(_g3).subs(_nv),1e-6)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）
assert abs(s3.y_events[0][0][0])<1e-6 and np.abs(s.y[0]-yl[0]).max()<1e-6

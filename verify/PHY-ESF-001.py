import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
x,k,Q,q,l,E0,m=sp.symbols('x k Q q l E0 m',positive=True)
X=sp.symbols('X',real=True)
V=k*Q/(l+X)-k*Q/(l-X)+E0*X
print('V simplified', sp.simplify(V-(-2*k*Q*X/(l**2-X**2)+E0*X)))
F=-q*sp.diff(V,X)  # force
print('F(0)=',sp.simplify(F.subs(X,0)))  # >0 means +x
# (2) turning point V(X)=0, X<0
sol=sp.solve(sp.Eq(V,0),X); print('roots V=0:',sol)
# (3) E0=40kQ/9l^2
Es=40*k*Q/(9*l**2)
Fs=sp.simplify(F.subs(E0,Es))
print('eq points:',sp.solve(sp.Eq(Fs,0),X))
V2=sp.diff(V,X,2).subs(E0,Es)
print('V\'\' at -l/2:',sp.simplify(V2.subs(X,-l/2)),' at l/2:',sp.simplify(V2.subs(X,l/2)))
Vs=V.subs(E0,Es)
vmax=sp.sqrt(2*q*(Vs.subs(X,l/2)-Vs.subs(X,-l/2))/m)
print('vmax=',sp.simplify(vmax))
print('turning:',sp.solve(sp.Eq(Vs,Vs.subs(X,l/2)),X))
# numerical: k=Q=q=l=m=1
kk=QQ=qq=ll=mm=1.0; E=40/9
def f(t,y):
    xx,v=y; return [v, qq*(kk*QQ/(ll+xx)**2+kk*QQ/(ll-xx)**2-E)/mm]
s=solve_ivp(f,[0,20],[0.5-1e-6,-1e-6],max_step=1e-3,rtol=1e-10,atol=1e-12)
print('num min x',s.y[0].min(),' max |v|',np.abs(s.y[1]).max(),' theory',4*np.sqrt(2)/3)
# part 2 numeric with E0=8/3: start 0 turn at -sqrt(1-2*3/8)=-0.5
E=8/3
s=solve_ivp(f,[0,10],[0,0],max_step=1e-3,rtol=1e-10,atol=1e-12)
print('E0=8/3 min x',s.y[0].min(),'max x',s.y[0].max(),'theory',-np.sqrt(1-2/E))
# (4) continuation: tiny push -> passes l/2 again and heads to B
E=40/9
ev=lambda t,y: y[0]-0.97; ev.terminal=True
s=solve_ivp(f,[0,200],[0.5-1e-6,-1e-4],events=ev,max_step=1e-2,rtol=1e-11,atol=1e-13)
print('reaches x=0.97 (near B)?',len(s.t_events[0])>0,' min x',s.y[0].min())

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
from scipy.optimize import brentq
_s=sp.symbols('_s',positive=True)
_vals=[{k:1.3,Q:.7,q:.45,l:1.6,m:.38,E0:1.9,X:.57,'x':.57}, {k:.8,Q:2.1,q:1.7,l:.9,m:2.3,E0:6.3,X:-.31,'x':-.31}]
_pt=lambda c,d: sp.integrate(k*c/_s**2,(_s,d,sp.oo))         # 点電荷の電位：クーロン力の仕事（無限遠から距離 d まで）
_V=_pt(Q,l+X)-_pt(Q,l-X)-sp.integrate(-E0,(X,0,X))            # 一様電場 −E0 の電位は O が基準
_F=-q*sp.diff(_V,X); _Ec=sp.solve(sp.Eq(_F.subs(X,0),0),E0)[0]
_Es=sp.Rational(40,9)*k*Q/l**2                                # (3)(4) の E0（問題文の値）
def _sim(v,x0,u0,E,T,stop):                                   # 運動方程式 m x''=F(x) の数値積分
    F_=sp.lambdify(X,_F.subs(E0,E).subs(v)/v[m])
    g=lambda t,y: y[1]; g.terminal=stop=='turn'; g.direction=1
    b=lambda t,y: y[0]-.95*v[l]; b.terminal=True
    r_=solve_ivp(lambda t,y:[y[1],F_(y[0])],[0,T],[x0,u0],events=[g,b],rtol=1e-10,atol=1e-13,max_step=T/400)
    return r_
def _roots(v,f):                                              # 管内を細かく走査して f(x)=0 の点をすべて拾う
    g=np.linspace(-.9999,.9999,4000)*float(v[l]); y=f(g)
    return [brentq(f,g[i],g[i+1],xtol=1e-14) for i in range(len(g)-1) if y[i]*y[i+1]<0]
_cut=lambda v: {a:b for a,b in v.items() if a not in (X,'x')}
_turn=lambda v: [r_ for r_ in _roots(v,sp.lambdify(X,_V.subs(_cut(v)))) if r_<-1e-9][0]
_f3=lambda v: sp.lambdify(X,_F.subs(E0,_Es).subs(_cut(v)))
_eq=lambda v: _roots(v,_f3(v))
_near=[r_ for r_ in sp.solve(sp.Eq(_V.subs(E0,_Es),_V.subs(E0,_Es).subs(X,l/2)),X) if r_.subs(l,1)<-sp.Rational(1,2)]
assert len(_near)==1 and all(len(_eq(v))==2 for v in _vals)   # つり合いは管内に2点だけ
check(__file__, [('1','V(x)',_V), ('2',1,_turn), ('3',1,[lambda v:_eq(v)[0],lambda v:_eq(v)[1]]), ('4',1,_near[0])], vals=_vals)
_vm=sp.sqrt(2*q/m*(_V.subs(E0,_Es).subs(X,l/2)-_V.subs(E0,_Es).subs(X,-l/2)))
_tex=[('2 E0の境',_Ec,2*k*Q/l**2), ('4 vmax',_vm,sp.Rational(4,3)*sp.sqrt(2*k*Q*q/(m*l)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(sp.sympify(_f).subs(_v),sp.sympify(_c).subs(_v)), _n
for _v in _vals:
    _w={a:b for a,b in _v.items() if a not in (X,'x',E0)}; _L=_w[l]; _T=float(sp.sqrt(m*_L**3/(k*Q*q)).subs(_w))
    # (2) 境の前後：動き出す向きが変わる。折り返しは V=0 の点で、O に戻る
    for _a,_sg in [(.98,1),(1.02,-1),(3,-1)]:
        _E=float(_Ec.subs(_w))*_a; _r=_sim(_w,0,0,_E,_T*.05,''); assert np.sign(_r.y[0][-1])==_sg
    _r=_sim(_w,0,0,_E,60*_T,'turn'); assert _ok(_r.y[0].min(),_turn({**_w,E0:_E}),1e-5)
    # (3) 管に沿った向きの安定性：小さくずらしたときの力の向き
    _ff=_f3(_w); _x1,_x2=_eq(_w); _h=1e-4*_L
    assert _ff(_x1-_h)>0>_ff(_x1+_h) and _ff(_x2-_h)<0<_ff(_x2+_h)          # −l/2 は安定、l/2 は不安定
    # (4) O 向きにわずかな速さ → 折り返しまでの最大の速さ → l/2 を越えて B へ
    _E=float(_Es.subs(_w)); _u=1e-4*float(_vm.subs(_w)); _r=_sim(_w,_L/2,-_u,_E,100*_T,'turn')
    assert len(_r.t_events[0])==1 and _ok(_r.y[0][-1],-.8*_L,1e-5) and _ok(np.abs(_r.y[1]).max(),_vm.subs(_w),1e-3)
    _r=_sim(_w,_L/2,-_u,_E,100*_T,''); assert len(_r.t_events[1])==1        # B の近くまで進む
    assert _r.y[1][-1]>1.5*float(_vm.subs(_w))        # 注意：越えた後は x=4l/5 から先で (4)の「最大値」より速い
    assert _ok(-_V.subs(E0,_Es).subs(X,.8*l).subs(_w),_V.subs(E0,_Es).subs(X,l/2).subs(_w))

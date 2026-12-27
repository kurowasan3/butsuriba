# P14-1: 上部を切り取ったループの飛び越し（切り口の角度と最低出発高さ）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
a,R,g,h,s=sp.symbols('alpha R g h s',positive=True)
# P=(R cos a, R sin a) (O原点), 速度向き (-sin a, cos a)
v2=sp.symbols('v2',positive=True)
t=sp.symbols('t',positive=True)
vx=-sp.sqrt(v2)*sp.sin(a); vy=sp.sqrt(v2)*sp.cos(a)
tf=2*vy/g
sol=sp.solve(sp.Eq(-vx*tf,2*R*sp.cos(a)),v2); print('v_P^2 =',sp.simplify(sol[0]))
hP=sp.simplify(R+R*sp.sin(a)+sol[0]/(2*g)); print('h =',hP)
da=sp.solve(sp.diff(hP,a),a); print('opt alpha',da, 'hmin',sp.simplify(hP.subs(a,sp.pi/4)))
# N>=0 条件: 2(h-R)/R >= 3 sin a
print('N at P margin/(mg):',sp.simplify((2*(hP-R)/R-3*sp.sin(a))))
# 2根の積
H=sp.symbols('H',positive=True)
print(sp.Poly(sp.expand((s+1/(2*s)-(H-1))*2*s),s).all_coeffs())
# 数値: alpha=45度, h=(1+sqrt2)R で P から放物運動し Q に到達, Q での速度が接線方向か
Rn,gn=1.0,9.8; al=np.pi/4; hn=(1+np.sqrt(2))*Rn
vP=np.sqrt(2*gn*(hn-Rn-Rn*np.sin(al)))
y0=[Rn*np.cos(al),Rn*np.sin(al),-vP*np.sin(al),vP*np.cos(al)]
# 放物線は Q で円に接する（符号変化しない）ので，x=-R cos a を通過する時刻で判定
ev=lambda t,y: y[0]+Rn*np.cos(al)
ev.terminal=True
r=solve_ivp(lambda t,y:[y[2],y[3],0,-gn],[0,5],y0,events=ev,rtol=1e-11,atol=1e-12)
x,y,u,w=r.y[:,-1]; print('landing',x,y,'Q',-Rn*np.cos(al),Rn*np.sin(al),'radial vel',(x*u+y*w)/Rn)
ts=np.linspace(0,r.t[-1],2001); yy=r.sol(ts) if r.sol is not None else None
# 飛行中は円の外側（切り取った部分）を通り，残った軌道と交わらないことの確認
for al in [np.pi/6,np.pi/4,np.pi/3,1.3]:
    hn=Rn*(1+np.sin(al)+1/(2*np.sin(al))); vP=np.sqrt(2*gn*(hn-Rn-Rn*np.sin(al)))
    T=2*vP*np.cos(al)/gn; ts=np.linspace(1e-6,T-1e-6,4001)
    X=Rn*np.cos(al)-vP*np.sin(al)*ts; Y=Rn*np.sin(al)+vP*np.cos(al)*ts-gn*ts**2/2
    rr=np.hypot(X,Y); ang=np.arctan2(Y,np.abs(X))
    print('alpha',al,'min r/R',rr.min(),'min elevation',ang.min(),'>=alpha',ang.min()>=al-1e-9)
# (5) 2根がともに (0,1) にある範囲の確認
for Hh in [2.42,2.45,2.49,2.5,2.6]:
    rts=np.roots([2,-2*(Hh-1),1]); print('h/R',Hh,'roots',np.round(rts,4),'prod',np.prod(rts).real)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{R:.43,g:9.8,h:1.13,a:.61}, {R:1.7,g:9.8,h:4.4,a:1.02}]
_q,_f=sp.symbols('_q _f',positive=True)
_vf=sp.solve(sp.Eq(m_:=_q/2+g*R*(1+sp.sin(_f)),g*h),_q)[0]   # エネルギー保存：仰角 _f の点での v^2
_hn=sp.solve(sp.Eq((_vf/R-g*sp.sin(_f)).subs(_f,a),0),h)[0]  # P での垂直抗力が 0 になる h
_h2=sp.solve(sp.Eq(_vf.subs(_f,a),sol[0]),h)[0]              # 放物運動が Q に届く v_P^2 と等しい
_cr=[_z for _z in sp.solve(sp.diff(_h2,a),a) if 0<_z<sp.pi/2]; assert len(_cr)==1
_hm=_h2.subs(a,_cr[0]); _S=sp.symbols('_S')
_pl=sp.Poly(sp.expand((_h2.subs(sp.sin(a),_S)-h)*_S/R),_S); _pr=_pl.nth(0)/_pl.nth(2)               # h=一定 の2次方程式の解の積
check(__file__, [('1','v_P',sp.sqrt(_vf.subs(_f,a))), ('2','h',_h2), ('4','h の最小値',_hm), ('4','α',_cr[0]), ('5',1,_pr)], vals=_vals)
_full=_hn.subs(a,sp.pi/2)                                    # 切り取りなし：最高点で垂直抗力 0
_tex=[('1 h の下限',_hn,R*(1+sp.Rational(3,2)*sp.sin(a))), ('4 一周の h',_full,sp.Rational(5,2)*R), ('5 範囲の下端',_hm,(1+sp.sqrt(2))*R)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    assert (h-_hn).subs(_s)>0 and (_full-_hm).subs(_s)>0 and all(_h2.subs(a,_z).subs(_s)>_hm.subs(_s) for _z in (.2,.7,.9,1.4))
    assert (_h2-_hn).subs(_s)>0                              # (3) Q（P と同じ高さ・同じ速さ）で垂直抗力が正
    for _z,_in in ((2.42,2),(2.45,2),(2.49,2),(2.51,1),(2.41,0)):                    # (1+√2)R<h<(5/2)R のときだけ角が2つ
        _rt=np.roots([float(_c.subs(h,_z*R)) for _c in _pl.all_coeffs()]); assert sum(1 for _c in _rt if abs(_c.imag)<1e-12 and 0<_c.real<1)==_in
    _al,_Rn=_s[a],_s[R]; _vp=float(sp.sqrt(sol[0]).subs(_s)); _tf=2*_vp*np.cos(_al)/_s[g]           # (3) 数値：Q に達し、速度は接線の向き
    _x,_y=_Rn*np.cos(_al)-_vp*np.sin(_al)*_tf, _Rn*np.sin(_al)+_vp*np.cos(_al)*_tf-_s[g]*_tf**2/2
    _vx,_vy=-_vp*np.sin(_al), _vp*np.cos(_al)-_s[g]*_tf
    assert _ok(_x,-_Rn*np.cos(_al)) and _ok(_y,_Rn*np.sin(_al)) and abs(_x*_vx+_y*_vy)<1e-9 and _x*_vy-_y*_vx>0
assert _ok(x,-Rn*np.cos(np.pi/4)) and _ok(y,Rn*np.sin(np.pi/4)) and abs(x*u+y*w)<1e-8                # 数値積分（α=45°、h は最小値）

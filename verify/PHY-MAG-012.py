# T20132-1 : 四重極磁場レンズの組（y で集束・z で発散）と2枚組の焦点
# レンズ内部はローレンツ力の3次元運動方程式を数値積分，レンズ外は直線運動（解析）
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
q,v,b,d=1.0,1.0,50.0,0.02     # m=1 で f=mv/(qbd)=1
def through_lens(s,xc,g,mass):
    # s=[x,y,z,vx,vy,vz] を x=xc-d/2 まで直進させ，レンズ内を積分して x=xc+d/2 の状態を返す
    s=np.array(s,float); t=(xc-d/2-s[0])/s[3]; s[:3]+=s[3:]*t
    def rhs(t,u):
        B=g*np.array([0,u[2],u[1]])          # (Bx,By,Bz)=(0, g z, g y)
        return np.concatenate([u[3:],q*np.cross(u[3:],B)/mass])
    ev=lambda t,u:u[0]-(xc+d/2); ev.terminal=True
    sol=solve_ivp(rhs,[0,10],s,events=ev,rtol=1e-11,atol=1e-13,max_step=d/200)
    return sol.y_events[0][0]
def cross_after(s,idx):
    # 直進して成分 idx が0になる x
    t=-s[idx]/s[3+idx]; return s[0]+s[3]*t if t>0 else None
def beam(y0,z0,lenses,mass=1.0):
    s=[-0.5,y0,z0,v,0,0]
    for xc,g in lenses: s=through_lens(s,xc,g,mass)
    return s
f=1.0/(q*b*d)
s=beam(1e-3,0,[(0,b)]); print('single y-cross x=',cross_after(s,1),' th f=',f)
s=beam(0,1e-3,[(0,b)]); print('single z virtual focus x=',s[0]-s[2]*s[3]/s[5],' th',-f)
for L in [0.5,0.3]:
    sy=beam(1e-3,0,[(0,b),(L,-b)]); sz=beam(0,1e-3,[(0,b),(L,-b)])
    print('L=',L,' y-focus behind lens2',cross_after(sy,1)-L,' th',f*(f-L)/L,' | z-focus',cross_after(sz,2)-L,' th',f*(f+L)/L)
for mm in [0.4,0.8]:
    fp=mm*f; sy=beam(1e-3,0,[(0,b),(0.5,-b)],mass=mm); c=cross_after(sy,1)
    print("m'=",mm,' y-cross behind lens2:',None if c is None else c-0.5,' th',fp*(fp-0.5)/0.5 if fp>0.5 else 'none')
F_,L_=sp.symbols('f L',positive=True)
lens=lambda fv: sp.Matrix([[1,0],[-1/fv,1]]); drift=lambda Lv: sp.Matrix([[1,Lv],[0,1]])
for nm,M in [('y',lens(-F_)*drift(L_)*lens(F_)),('z',lens(F_)*drift(L_)*lens(-F_))]:
    y,th=M*sp.Matrix([1,0]); print(nm,'back focal',sp.simplify(-y/th))
print('L=f/2:', sp.simplify((F_*(F_+L_)/L_).subs(L_,F_/2)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_q,_v,_b,_d,_m,_y,_z,_f,_L,_y0,_z0=sp.symbols('q v b d m y z f L y0 z0',positive=True)
_F=lambda g,y,z: _q*sp.Matrix([_v,0,0]).cross(sp.Matrix([0,g*z,g*y]))          # q v×B を成分で
def _lens(g,y,z,ty,tz,mass):                                                  # 力積 F・d/v を運動量 mass・v で割った角だけ向きが変わる
    F=_F(g,y,z); return ty+F[1]*_d/_v/(mass*_v), tz+F[2]*_d/_v/(mass*_v)
_ty,_tz=_lens(_b,_y0,_z0,0,0,_m)
_ty2,_tz2=_lens(-_b,_y0+_L*_ty,_z0+_L*_tz,_ty,_tz,_m)
_xy,_xz=-(_y0+_L*_ty)/_ty2, -(_z0+_L*_tz)/_tz2                                # レンズ2の中心から交点まで
_inf=lambda e: sp.simplify(e.subs(_b,_m*_v/(_q*_d*_f)))                       # b を f で表す
_L4=sp.solve(sp.Eq(_inf(_xy),_f),_L); assert len(_L4)==1; _L4=_L4[0]
_vals=[{_q:1.3,_v:2.7,_b:.83,_d:.021,_m:.47,_y:.013,_z:.029,_y0:.017,_z0:.031},{_q:.6,_v:1.9,_b:3.1,_d:.037,_m:2.2,_y:.023,_z:.011,_y0:.041,_z0:.019}]
for _s,_r in zip(_vals,(.37,.81)): _s[_f]=_s[_m]*_s[_v]/(_s[_q]*_s[_b]*_s[_d]); _s[_L]=_r*_s[_f]
check(__file__, [('1','F_y',_F(_b,_y,_z)[1]), ('1','F_z',_F(_b,_y,_z)[2]), ('2',1,-_y0/_ty), ('2',2,-_z0/_tz), ('3','xy面',_xy), ('3','xz面',_xz),
                 ('4','L',_L4), ('4','xz面の距離',_inf(_xz).subs(_L,_L4))], vals=_vals)
# 記述欄の式：(2) の角、(5) の m' の下限（L=f/2 のまま質量だけ変え、レンズ2の後方で交わる条件を走査で探す）
_mp=sp.symbols('mp',positive=True)
_a,_=_lens(_b,_y0,_z0,0,0,_mp); _a2,_=_lens(-_b,_y0+_L*_a,_z0,_a,0,_mp); _g=-(_y0+_L*_a)/_a2
_tex=[]
for _s in _vals:
    _tex+=[('(2) xy面の角',float(_ty.subs(_s)),-_s[_q]*_s[_b]*_s[_d]/(_s[_m]*_s[_v])*_s[_y0]), ('(2) xz面の角',float(_tz.subs(_s)),_s[_q]*_s[_b]*_s[_d]/(_s[_m]*_s[_v])*_s[_z0])]
    _h=sp.lambdify(_mp,_g.subs({**_s,_L:_s[_f]/2})); _r=np.arange(.0005,20,.001)*_s[_m]; _ok5=_h(_r)>0
    assert (~_ok5).any() and np.count_nonzero(np.diff(_ok5.astype(int)))==1 and _ok5[-1]      # 境は1つだけで、上側すべてで交わる
    _lo,_hi=_r[np.argmax(_ok5)-1],_r[np.argmax(_ok5)]
    for _ in range(60): _c=(_lo+_hi)/2; _lo,_hi=(_lo,_c) if _h(_c)>0 else (_c,_hi)
    _tex.append(("(5) m' の下限",_hi,_s[_m]/2))
for _n,_c,_w in _tex: assert abs(_c-_w)<=1e-6*abs(_w), _n
# 3次元の運動方程式の数値積分（厚さ d=0.02f）とも、d/f 程度のずれの範囲で一致
for _LL in (.5,.3):
    _sy=beam(1e-3,0,[(0,b),(_LL,-b)]); _sz=beam(0,1e-3,[(0,b),(_LL,-b)])
    assert abs(cross_after(_sy,1)-_LL-f*(f-_LL)/_LL)<.03*f*(f-_LL)/_LL and abs(cross_after(_sz,2)-_LL-f*(f+_LL)/_LL)<.03*f*(f+_LL)/_LL
for _mm in (.2,.35,.47,.53,.7,1.5,4.): assert (cross_after(beam(1e-3,0,[(0,b),(.5,-b)],mass=_mm),1) is not None)==(_mm>.5), _mm
print('PHY-MAG-012：記述欄の式',len(_tex)//2,'個と一致')

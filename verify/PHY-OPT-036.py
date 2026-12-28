import sympy as sp
a,b,f=sp.symbols('a b f',positive=True)
h1,h2,d=sp.Rational(12),sp.Rational(3),sp.Rational(30)
h0=sp.sqrt(h1*h2); mag=sp.sqrt(h1/h2)
sol=sp.solve([sp.Eq(b/a,mag),sp.Eq(b-a,d)],[a,b],dict=True)[0]
D=sol[a]+sol[b]; F=sol[a]*sol[b]/D
print('h0',h0,'D',D,'f',F,'check lens eq',sp.simplify(1/sol[a]+1/sol[b]-1/F))
# the other position: a'=b, b'=a -> magnification a/b
print('m2 =',sol[a]/sol[b],'image2',h0*sol[a]/sol[b])
# merging: quadratic a^2 - D a + D f = 0 discriminant
Dv=sp.symbols('D',positive=True); print('disc zero at',sp.solve(sp.Eq(Dv**2-4*Dv*F,0),Dv))

# 登録した答えとの照合
import numpy as np
from scipy.optimize import fsolve, minimize_scalar
_ok=lambda a_,b_,t_=1e-6: abs(float(a_)-float(b_))<=t_*abs(float(b_))+1e-12
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c_,w_,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c_).subs(s_),sp.sympify(w_).subs(s_)), nm
def _two(h_,D_,f_):                      # レンズの式 1/a+1/(D-a)=1/f の2つの解での倍率 -b/a から、像の高さ（負：倒立）と位置
    as_=np.sort(np.roots([1,-D_,D_*f_])); return [-h_*(D_-p_)/p_ for p_ in as_], as_
def _eq(v_):
    if v_[1]<=4*v_[2] or min(v_)<=0: return [1e3,1e3,1e3]
    hs,as_=_two(*v_); return [hs[0]+12,hs[1]+3,as_[1]-as_[0]-30]
_found=[]                                # 未知数 (h,D,f) を、いろいろな出発点から解く（解は1組だけ）
for _h in (2,5,9,20):
    for _D in (40,75,120,300):
        for _r in (.05,.15,.24):
            _v,_,_ier,_=fsolve(_eq,[_h,_D,_r*_D],full_output=True)
            if _ier==1 and max(map(abs,_eq(_v)))<1e-8: _found.append(_v)
assert len(_found)>=5 and np.ptp(np.array(_found),axis=0).max()<1e-6
_hh,_DD,_ff=_found[0]
_mn=minimize_scalar(lambda a_:a_+1/(1/_ff-1/a_),bounds=(_ff*1.01,_ff*20),method='bounded',options=dict(xatol=1e-9))    # 実像ができる D の最小
_im=-_hh*(_mn.fun-_mn.x)/_mn.x           # そのときの像の高さ
_tab=[('1 物体',_hh,6,[{}]), ('2 D',_DD,90,[{}]), ('2 f',_ff,20,[{}]), ('3 距離',_mn.fun,80,[{}]), ('3 像（倒立）',_im,-6,[{}]),
      ('1 物体（式）',h0,6,[{}]), ('2 D（式）',D,90,[{}]), ('2 f（式）',F,20,[{}])]
_cmp(_tab)
_gap=[np.diff(_two(_hh,_d,_ff)[1])[0] for _d in (90,87,84,81,80.01)]; assert all(np.diff(_gap)<0) and _gap[-1]<1     # 近づけると2つの位置は互いに近づく
assert abs(np.roots([1,-79.,79*_ff])[0].imag)>1                                 # 80 cm より近いと像はできない
print('PHY-OPT-036：答えの値',len(_tab),'個と一致')

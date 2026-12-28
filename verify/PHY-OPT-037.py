# Q053-1: diverging lens moved between eye and object; angular size and clear-vision range
import sympy as sp
x,D,f,h,s=sp.symbols('x D f h s',positive=True)
a=D-x                     # object distance from lens
# thin lens 1/a+1/b=1/F with F=-f ; b<0 => virtual image on object side
F=-f
b=sp.simplify(1/(1/F-1/a))
img_from_lens=sp.simplify(-b)          # distance of virtual image from lens (object side)
print('image dist from lens',img_from_lens)
mag=sp.simplify(-b/a)                  # lateral magnification (positive=erect)
print('magnification',mag)
y=sp.simplify(x+img_from_lens)         # image distance from eye
theta=sp.simplify(h*mag/y)
print('theta',sp.factor(theta))
den=sp.expand(sp.simplify(h*f/theta))
print('denominator',den)
print('symmetry theta(x)-theta(D-x):',sp.simplify(theta-theta.subs(x,D-x)))
xm=sp.solve(sp.diff(den,x),x); print('extremum x',xm)
print('ratio min/theta0',sp.simplify(theta.subs(x,D/2)/theta.subs(x,0)))
num={D:1,f:sp.Rational(1,2),s:sp.Rational(4,5)}
print('ratio numeric',(theta.subs(x,D/2)/theta.subs(x,0)).subs(num))
sol=sp.solve(sp.Eq(y.subs(num),num[s]),x); print('y=s solutions',[sp.N(v) for v in sol])
print('dy/dx',sp.simplify(sp.diff(y,x)))
# numerical check by brute force sampling
import numpy as np
yy=sp.lambdify(x,y.subs(num)); xs=np.linspace(0,1,100001)
ok=xs[yy(xs)<=0.8]; print('clear range numeric',ok.min(),ok.max())
th=sp.lambdify(x,(theta/h).subs(num)); print('argmin',xs[np.argmin(th(xs))])

# 登録した答えとの照合
_ok=lambda a_,b_,t_=1e-6: abs(float(a_)-float(b_))<=t_*abs(float(b_))+1e-12
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c_,w_,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c_).subs(s_),sp.sympify(w_).subs(s_)), nm
_s,_h2=sp.symbols('s_ h2')                 # 物体の先端から出て眼（高さ 0）に入る光線：凹レンズで傾きが（高さ）/f だけ外へ
_sl=sp.solve(sp.Eq((h+_s*(D-x))+(_s+(h+_s*(D-x))/f)*x,0),_s)[0]
_ray=-(_sl+(h+_sl*(D-x))/f)                # 眼に入る光線の傾き＝視角
_vs=[{D:1.37,f:.43,x:.52,h:.013},{D:.88,f:.71,x:.61,h:.027}]
_x0=sp.solve(sp.diff(theta,x),x); assert len(_x0)==1
_yn=lambda v_: float(y.subs(num).subs(x,v_))
_lo,_hi=0.,1.                              # y=s となる x（二分法）
for _ in range(60):
    _m=(_lo+_hi)/2; _lo,_hi=(_m,_hi) if _yn(_m)<=.8 else (_lo,_m)
_tab=[('1 y',y,x+f*(D-x)/(D+f-x),_vs), ('1 視角',theta,f*h/(f*D+D*x-x**2),_vs), ('1 視角（光線）',_ray,f*h/(f*D+D*x-x**2),_vs),
      ('2 最小の x',_x0[0],D/2,_vs), ('2 倍率',theta.subs(x,_x0[0])/sp.limit(theta,x,0),4*f/(D+4*f),_vs),
      ('2 x→D',sp.limit(theta,x,D),sp.limit(theta,x,0),_vs), ('2 対称',theta.subs(x,D-x),theta,_vs),
      ('3 上限',float('%.2g'%_lo),.57,[{}])]
_cmp(_tab)
for _v in _vs:                             # はじめ減少し、x=D/2 で最小、その後増加
    _t=sp.lambdify(x,theta.subs({k_:v_ for k_,v_ in _v.items() if k_!=x}))(np.linspace(0,1,401)*_v[D])
    assert np.argmin(_t)==200 and np.all(np.diff(_t[:201])<0) and np.all(np.diff(_t[200:])>0)
assert ok.min()==0 and len(ok)==round(ok.max()/1e-5)+1 and abs(ok.max()-_lo)<2e-5      # 見える範囲は x=0 から切れ目なく上限まで
assert abs(xs[np.argmin(th(xs))]-.5)<2e-5
print('PHY-OPT-037：答えの式',len(_tab),'個と一致（上限の計算値 %.4f m）'%_lo)

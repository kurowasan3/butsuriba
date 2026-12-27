# O20081-1 : ばねにつながれた斜面台の上をすべり降りる小物体
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,k,g,th,t=sp.symbols('m M k g theta t',positive=True)
X,A,N=sp.symbols('X A N')
s,c=sp.sin(th),sp.cos(th)
# 台の加速度 A(右向き). 小物体の法線方向加速度 = A·n, n=(-s,c)
eqN=sp.Eq(m*(-A*s),N-m*g*c)
eqW=sp.Eq(M*A,-k*X+N*s)
sol=sp.solve([eqN,eqW],[A,N]); print('A=',sp.simplify(sol[A]),' N=',sp.simplify(sol[N]))
Om2=k/(M+m*s**2); Xc=m*g*s*c/k
print('check A=-Om2(X-Xc):',sp.simplify(sol[A]+Om2*(X-Xc)))
Om=sp.sqrt(Om2)
ell=sp.Rational(1,2)*g*s*sp.pi**2/Om2+2*Xc*c
print('ell=',sp.simplify(ell))
# 速さとエネルギー
v=g*s*sp.pi/Om
print('energy check:',sp.simplify(m*g*ell*s-(sp.Rational(1,2)*m*v**2+sp.Rational(1,2)*k*(2*Xc)**2)))
ratio=sp.simplify((sp.Rational(1,2)*k*(2*Xc)**2)/(sp.Rational(1,2)*m*v**2)); print('spring/KE=',ratio)
Nmin=sp.simplify(sol[N].subs(X,0)); Nend=sp.simplify(sol[N].subs(X,2*Xc)); print('N(0)=',sp.factor(Nmin),' N(end)=',sp.factor(Nend))
# 数値: 2自由度 (X, 斜面に沿った相対位置 sr) をラグランジュ方程式で積分
mv,Mv,kv,gv,tv=1.0,2.0,30.0,9.8,np.radians(35)
sv,cv=np.sin(tv),np.cos(tv)
ell_n=float(ell.subs({m:mv,M:Mv,k:kv,g:gv,th:tv})); Om_n=float(Om.subs({m:mv,M:Mv,k:kv,g:gv,th:tv}))
# 小物体位置 = (X + sr*cv, sr*sv) ; sr: 斜面下端からの距離
# L = 1/2 M Xd^2 + 1/2 m[(Xd+srd cv)^2+(srd sv)^2] - m g sr sv - 1/2 k X^2
def f(tt,y):
    Xv,sr,Xd,srd=y
    Mat=np.array([[Mv+mv, mv*cv],[mv*cv, mv]])
    rhs=np.array([-kv*Xv, -mv*gv*sv])
    acc=np.linalg.solve(Mat,rhs)
    return [Xd,srd,acc[0],acc[1]]
def ev(tt,y): return y[1]
ev.terminal=True
sl=solve_ivp(f,(0,10),[0,ell_n,0,0],events=ev,rtol=1e-11,atol=1e-12)
te=sl.t_events[0][0]; ye=sl.y_events[0][0]
print('reach foot t=',te,' pi/Om=',np.pi/Om_n,' X=',ye[0],' 2Xc=',2*float(Xc.subs({m:mv,k:kv,g:gv,th:tv})),' Xdot=',ye[2])
vb=np.hypot(ye[2]+ye[3]*cv, ye[3]*sv); print('block speed',vb,' theory',float(v.subs({m:mv,M:Mv,k:kv,g:gv,th:tv})))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_l=sp.symbols('l',positive=True); _tt=sp.symbols('_tt',positive=True)
_vals=[{m:1.3,M:2.1,k:27.,g:9.8,th:.55,t:.31,X:.12,A:1.7,_l:.93}, {m:.7,M:3.4,k:11.,g:9.8,th:.93,t:.17,X:.05,A:.6,_l:1.4}]
_N=sp.solve(eqN,N)[0]                                        # 斜面に垂直な方向の運動方程式から
_Om=sp.sqrt(-sp.diff(sol[A],X)); _Xc=sp.solve(sol[A],X)[0]   # A=-Ω^2(X-X_c)
_as=sp.simplify((-sol[N]*s*c+(sol[N]*c-m*g)*s)/m)            # 床から見た加速度 (-N s, N c - m g)/m の (c,s) 成分
_dist=_l+sp.integrate(sp.integrate(_as,(_tt,0,_tt)),(_tt,0,t))-X*c    # 小物体の変位から台の変位の斜面方向の成分を引く
_te=sp.pi/_Om; _Xe=_Xc*(1-sp.cos(_Om*_te))                   # 台がはじめて静止する時刻と位置（X(0)=0，初速 0）
_ls=sp.solve(_dist.subs({t:_te,X:_Xe}),_l)[0]
check(__file__, [('1','N',_N), ('1','Ω',_Om), ('1','X_c',_Xc), ('2','加速度の成分',_as), ('2','距離',_dist), ('3','l',_ls),
                 ('5','最小値',sol[N].subs(X,0)), ('5','最大値',sol[N].subs(X,_Xe))], vals=_vals)
_v=-_as*_te                                                  # 斜面に垂直な速度は台の速度 0 と同じなので 0
_tex=[('4 v',_v,sp.pi*g*s*sp.sqrt((M+m*s**2)/k)), ('4 比',(k*_Xe**2/2)/(m*_v**2/2),4*m*c**2/(sp.pi**2*(M+m*s**2)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals: assert sp.diff(sol[N],X).subs(_s)>0 and sol[N].subs(X,0).subs(_s)>0      # N は X とともに増え，常に正
_nv={m:mv,M:Mv,k:kv,g:gv,th:tv}; _Nt=[float(sol[N].subs(_nv).subs(X,_x)) for _x in sl.y[0]]
_numc=[('ell',ell_n,_ls.subs(_nv),1e-9), ('t',te,_te.subs(_nv),1e-6), ('X',ye[0],_Xe.subs(_nv),1e-6), ('v',vb,_v.subs(_nv),1e-6),
       ('Nmin',min(_Nt),sol[N].subs(X,0).subs(_nv),1e-6), ('Nmax',max(_Nt),sol[N].subs(X,_Xe).subs(_nv),1e-6)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）
assert abs(ye[2])<1e-6 and sl.y[2][1:-1].min()>0            # 下端に達した瞬間に，台がはじめて静止する

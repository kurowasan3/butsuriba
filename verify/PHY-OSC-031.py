# J022-1 検証：一定の加速度で下げる板からばねにつるした物体が離れる位置と，その後の振幅（ゆっくり／急に の両極限をつなぐ）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,k,g,al,x=sp.symbols('m k g alpha x',positive=True)
x1=m*(g-al)/k; v1sq=2*al*x1
print('x1 =',x1,' v1^2 =',sp.factor(v1sq))
Wp=-sp.integrate(m*(g-al)-k*x,(x,0,x1)); print('work by plate =',sp.factor(Wp))
# エネルギー収支で v1 を別に求める
v1sq_E=sp.solve(sp.Eq(sp.Rational(1,2)*m*sp.Symbol('V')**2, m*g*x1-sp.Rational(1,2)*k*x1**2+Wp),sp.Symbol('V'))
print('v1 from energy:',[sp.simplify(s**2-v1sq) for s in v1sq_E])
A2=sp.factor((m*g/k-x1)**2+v1sq*m/k); print('A^2 =',A2)
xmax=m*g/k+sp.sqrt(A2); print('x max =',sp.simplify(xmax))
print('limits:',sp.limit(xmax,al,0),sp.limit(xmax,al,g))
sol=sp.solve(sp.Eq(xmax,sp.Rational(3,2)*m*g/k),al); print('alpha for 3/2:',sol)
# 再接触しないこと＆数値シミュレーション
mn,kn,gn=1.0,50.0,9.8
for aln in [0.5,2.0,gn*(1-np.sqrt(3)/2),6.0,9.0]:
    def rhs(t,y):
        X,Vv=y; plate=0.5*aln*t*t
        acc=gn-kn*X/mn
        return [Vv,acc]
    # 接触中は X=plate；N=m(g-al)-kX >=0 の間
    t1=np.sqrt(2*(mn*(gn-aln)/kn)/aln); X1=0.5*aln*t1**2; V1=aln*t1
    s=solve_ivp(rhs,[t1,t1+3],[X1,V1],max_step=1e-4,rtol=1e-10,atol=1e-12)
    gap=0.5*aln*s.t**2 - s.y[0]   # 板 - 物体 (>0 なら板の方が下)
    print(f'alpha={aln:.3f} numeric xmax={s.y[0].max():.6f} formula={float(xmax.subs({m:mn,k:kn,g:gn,al:aln})):.6f}  min gap after leave={gap[10:].min():.2e}')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_X=sp.symbols('_X')
_x1=sp.solve(sp.Eq(m*g-k*_X,m*al),_X)[0]                      # 板の力が 0 になる伸び
_v1=sp.sqrt(2*al*_x1); _W=sp.integrate(m*al-m*g+k*x,(x,0,_x1))      # 板の力（下向き正）× 変位
_xm=sp.solve(sp.Eq(k*_X**2/2-m*g*_X,k*_x1**2/2-m*g*_x1+m*_v1**2/2),_X)      # 離れた後のエネルギー保存（速さ 0）
_vals=[{m:.6,k:23,g:9.8,al:2.7}, {m:1.7,k:54,g:9.8,al:7.9}]
_xm=max(_xm,key=lambda z: float(z.subs(_vals[0])))
_al=[_q for _q in sp.solve(sp.Eq(_xm,sp.Rational(3,2)*m*g/k),al) if 0<float(_q.subs(g,1))<1]; assert len(_al)==1
check(__file__, [('1','x_1',_x1), ('1','v_1',_v1), ('2','W',_W), ('3','A',_xm-m*g/k), ('3','x_max',_xm), ('4','α→0のとき',sp.limit(_xm,al,0)), ('4','α→gのとき',_xm.subs(al,g)), ('5','α',_al[0])], vals=_vals)
# 数値積分：離れたあとの最大の伸び、板に再び触れないこと
assert gap[10:].min()>0 and _ok(s.y[0].max(),_xm.subs({m:mn,k:kn,g:gn,al:aln}))
for _a in (.5,2.0,6.0):
    _n={m:mn,k:kn,g:gn,al:_a}; _t=float((_v1/al).subs(_n))
    _so=solve_ivp(lambda t,y: [y[1],gn-kn*y[0]/mn],[_t,_t+3],[float(_x1.subs(_n)),float(_v1.subs(_n))],max_step=2e-3,rtol=1e-10,atol=1e-12)
    assert (.5*_a*_so.t**2-_so.y[0])[10:].min()>0 and _ok(_so.y[0].max(),_xm.subs(_n),1e-5)

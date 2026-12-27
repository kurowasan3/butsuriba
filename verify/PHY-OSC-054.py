# PHY-OSC-054 回転するシリンダー内のピストンと等温気体
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,L,n,R,T,x,w=sp.symbols('m L n R T x omega',positive=True)
K=n*R*T
# つり合い m w^2 x = nRT/(L-x)
w2=K/(m*x*(L-x))
print('omega^2(x)=',sp.simplify(w2))
print('d(omega^2)/dx=0 at', sp.solve(sp.diff(w2,x),x))
# 安定条件：d/dx[ K/(L-x) - m w^2 x ] >0  at equilibrium
stab=sp.simplify((sp.diff(K/(L-x),x)-m*w2).subs({}))
print('stiffness=',sp.factor(stab))   # >0 iff x>L/2
# (3) x0=2L/3 -> x2=5L/6
w1sq=w2.subs(x,2*L/3); w2sq=w2.subs(x,5*L/6)
print('w1^2=',sp.simplify(w1sq),' w2^2=',sp.simplify(w2sq))
Wgas=K*sp.log((L-2*L/3)/(L-5*L/6))
print('W_C =',sp.simplify(Wgas))
KE=sp.Rational(1,2)*m*w2sq*(5*L/6)**2
print('motor work =',sp.simplify(Wgas+KE))
# (4) x0=L/4
wj=w2.subs(x,L/4); print('jump omega^2=',sp.simplify(wj))
xf=sp.solve(sp.Eq(w2,wj),x); print('equilibria at same omega:',xf)
Ed=sp.Rational(1,2)*m*wj*((3*L/4)**2-(L/4)**2)-K*sp.log((L-L/4)/(L-3*L/4))
print('dissipated=',sp.simplify(Ed), float(sp.simplify(Ed/K)))
# ---- numerical check (units m=L=K=1) ----
mm=1.0;LL=1.0;KK=1.0
# (3) slow ramp in rotating frame with omega(t), radial eq: m(x''-w^2 x) = -K/(L-x) (with tiny damping to suppress oscillation? no: use very slow ramp)
w1=np.sqrt(4.5); w2f=np.sqrt(36/5); Tr=4000.0
def om(t): return w1+(w2f-w1)*min(t/Tr,1.0)
def dom(t): return (w2f-w1)/Tr if t<Tr else 0.0
def f(t,y):
    x,v,Wm,Wg=y; o=om(t)
    a=o*o*x-KK/(LL-x)/mm
    N=mm*(2*o*v+dom(t)*x)       # tangential wall force
    return [v,a,N*o*x, KK/(LL-x)*v]  # motor power, work on gas = p dV(-) -> F*v
y0=[2/3,0,0,0]
s=solve_ivp(f,[0,Tr+50],y0,rtol=1e-10,atol=1e-12,max_step=1.0)
x_end=s.y[0,-1]; print('num x_end',x_end,'(5/6=0.8333)')
print('num work on gas',s.y[3,-1],' ln2=',np.log(2))
print('num motor work',s.y[2,-1],' theory',np.log(2)+2.5)
# (4) jump at constant omega with damping c
wj2=16/3; c=0.05
def g(t,y):
    x,v,E=y
    a=wj2*x-KK/(LL-x)/mm-c*v/mm
    return [v,a,c*v*v]
s2=solve_ivp(g,[0,3000],[0.25+1e-6,0,0],rtol=1e-10,atol=1e-12,max_step=0.5)
print('num final x',s2.y[0,-1],' dissipated',s2.y[2,-1],' theory',4/3-np.log(3))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_vals=[{n:.31,R:8.31,T:293.,m:1.7,L:.64,x:.47}, {n:1.2,R:8.31,T:350.,m:.45,L:1.9,x:1.1}]
_w2=sp.solve(sp.Eq(m*w**2*x,K/(L-x)),w)[0]**2                # 遠心力＝気体が押す力
_a,_b=2*L/3,5*L/6
_WC=sp.integrate(sp.simplify(m*_w2*x),(x,_a,_b))
_WM=m*_a**2*_w2.subs(x,_a)/2+sp.integrate(sp.simplify(m*x**2*sp.diff(_w2,x)/2+2*m*x*_w2),(x,_a,_b))      # 側壁の力のモーメント＝角運動量 m x^2 ω の変化率，仕事率はその ω 倍
_stf=lambda ww: sp.diff(K/(L-x)-m*ww*x,x)                    # もどす力（内向き）の傾き
_wj=_w2.subs(x,L/4); _xf=[z for z in sp.solve(sp.Eq(_w2,_wj),x) if _stf(_wj).subs(x,z).subs(_vals[0])>0]; assert len(_xf)==1
_Ed=sp.integrate(m*_wj*x-K/(L-x),(x,L/4,_xf[0]))             # 遠心力と気体の力がした仕事が，すべて摩擦熱になる
check(__file__, [('1','ω^2',_w2), ('3','ω_1^2',_w2.subs(x,_a)), ('3','ω_2^2',_w2.subs(x,_b)), ('3','W_C',_WC), ('3','W_M',_WM), ('4','x_f',_xf[0]), ('4','E_d',_Ed)], vals=_vals)
_y=sp.symbols('_y',positive=True); _st=_stf(_y).subs(_y,_w2)
_tex=[('2 境目',sp.solve(sp.numer(sp.together(sp.simplify(_st))),x)[0],L/2)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals: assert _st.subs(x,.52*L).subs(_s)>0>_st.subs(x,.48*L).subs(_s)      # x>L/2 で安定
_nv={n:1,R:1,T:1,m:1,L:1}
assert abs(float((_Ed/K).subs(_nv))-.235)<5e-4               # 約 0.235 nRT
_numc=[('x',x_end,_b.subs(_nv),1e-3), ('W_C',s.y[3,-1],_WC.subs(_nv),1e-3), ('W_M',s.y[2,-1]+.5*w1**2*(2/3)**2,_WM.subs(_nv),1e-3),      # 数値は ω1 からなので，それまでの m x0^2 ω1^2/2 を足す
       ('x_f',s2.y[0,-1],_xf[0].subs(_nv),1e-6), ('E_d',s2.y[2,-1],_Ed.subs(_nv),1e-5)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）

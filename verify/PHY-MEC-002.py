# 改題（2026-12-30）：粗い水平な棒の環 A からつるした振り子 B。A が滑らない条件、なめらかな棒での最下点の張力
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,g,l,th=sp.symbols('m M g l theta',positive=True)
# (1)(2) ベクトルで：B の位置 (l sinθ, -l cosθ)、A は原点で静止
v2=2*g*l*sp.cos(th)
T=sp.simplify(m*g*sp.cos(th)+m*v2/l)
N=M*g+T*sp.cos(th); f=T*sp.sin(th)
ths=np.linspace(0,np.pi/2,200001)
fn=sp.lambdify(th,f.subs({m:1,g:1}),'numpy'); k=np.argmax(fn(ths)); assert abs(ths[k]-np.pi/4)<1e-4 and abs(fn(ths[k])-1.5)<1e-9
# (3) f/N の最大を数値で
for Mv,mv in ((1,1),(2.3,0.7)):
    r=sp.lambdify(th,(f/N).subs({m:mv,M:Mv,g:1}),'numpy')(ths); k=np.argmax(r)
    assert abs(r[k]-3*mv/(2*np.sqrt(Mv*(Mv+3*mv))))<1e-8 and abs(np.tan(ths[k])-np.sqrt(1+3*mv/Mv))<1e-3
# (4) なめらかな棒：A の位置 X、角 θ の運動方程式を数値積分し、最下点での張力を B の加速度から求める
def tension_bottom(Mv,mv,lv=1.0,gv=1.0):
    def rhs(t,y):
        X,q,Xd,qd=y
        # 運動方程式：(M+m)X'' + m l (cos q q'' - sin q q'^2) = 0 ;  m l cos q X'' + m l^2 q'' = -m g l sin q
        A=np.array([[Mv+mv, mv*lv*np.cos(q)],[mv*lv*np.cos(q), mv*lv**2]])
        b=np.array([mv*lv*np.sin(q)*qd**2, -mv*gv*lv*np.sin(q)])
        Xdd,qdd=np.linalg.solve(A,b); return [Xd,qd,Xdd,qdd]
    ev=lambda t,y:y[1]; ev.terminal=True; ev.direction=-1
    s=solve_ivp(rhs,[0,50],[0,np.pi/2,0,0],events=ev,rtol=1e-11,atol=1e-12)
    X,q,Xd,qd=s.y_events[0][0]; _,_,Xdd,qdd=rhs(0,[X,q,Xd,qd])
    # B の鉛直加速度 = d²(-l cos q)/dt² = l(cos q qd² + sin q qdd)、張力 T - m g = m a_y
    ay=lv*(np.cos(q)*qd**2+np.sin(q)*qdd); return mv*gv+mv*ay
for Mv,mv in ((1,1),(3,0.5)):
    assert abs(tension_bottom(Mv,mv)-mv*(3+2*mv/Mv))<1e-7
Tb=tension_bottom(1.7,0.9,1.0,9.8)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:0.9,M:1.7,g:9.8,l:1.0,th:0.37},{m:2.2,M:0.6,g:3.1,l:0.4,th:1.1}]
check(__file__,[('1','v',sp.sqrt(v2)),('1','T',T),('2','N',N),('2','f',f),('2','θ',45),('2','最大値',sp.Rational(3,2)*m*g),
 ('3','μ_0',3*m/(2*sp.sqrt(M*(M+3*m)))),('3','tanθ',lambda s:np.sqrt(1+3*s[m]/s[M])),('4','張力',lambda s:tension_bottom(s[M],s[m],s[l],s[g]))],vals=vals,tol=1e-6)

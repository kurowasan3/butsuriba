# 改題（2026-12-30）：ばね1でつるした小物体が途中から板つきのばね2（3k）を押す区分線形の振動
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,g,k,d,b=sp.symbols('m g k d b',positive=True); x=sp.symbols('x',real=True)
F1=-k*x-m*g; F2=-k*x-m*g+3*k*(-d-x)
x1=sp.solve(F1,x)[0]; x2=sp.solve(F2,x)[0]
w1=sp.sqrt(-sp.diff(F1,x)/m); w2=sp.sqrt(-sp.diff(F2,x)/m)
def simulate(mm,gg,kk,dd,x0,tmax=30):
    def f(t,y):
        X=y[0]; F=-kk*X-mm*gg+(3*kk*(-dd-X) if X<-dd else 0)
        return [y[1],F/mm]
    ev=lambda t,y:y[1]; ev.direction=1     # 速度が負→正：最下点
    s=solve_ivp(f,[0,tmax],[x0,0],events=ev,rtol=1e-11,atol=1e-13,max_step=1e-3)
    lows=s.t_events[0]; return s.y_events[0][0][0], lows[1]-lows[0]
N={m:1.3,g:9.8,k:7.0}
# (2) d=mg/k, release at O
dd=float((m*g/k).subs(N)); low2,T2=simulate(1.3,9.8,7.0,dd,0.0)
v_c=sp.sqrt((k/m)*((m*g/k)**2-(m*g/k-d)**2)).subs(d,m*g/k)   # エネルギー（中心-a、振幅a の単振動）
# エネルギー保存で別に：0→-d で 0 = (1/2)mv^2 - m g d + (1/2)k d^2
vE=sp.sqrt((2*m*g*d-k*d**2)/m).subs(d,m*g/k)
assert sp.simplify(v_c-vE)==0
# 最下点：エネルギー保存 (1/2)k x^2 + m g x + (3/2)k (x+d)^2 = 0 （O から静止で出発）
xl=sp.symbols('xl',real=True)
low_sym=min(sp.solve(sp.Rational(1,2)*k*xl**2+m*g*xl+sp.Rational(3,2)*k*(xl+m*g/k)**2,xl),key=lambda e:float(e.subs(N)))
T_sym=sp.pi/w1+sp.pi/w2
assert abs(float(low_sym.subs(N))-low2)<1e-6 and abs(float(T_sym.subs(N))-T2)<1e-6
# (3) release at -mg/k+b
bb=0.83; low3,T3=simulate(1.3,9.8,7.0,dd,-dd+bb)
E3=sp.Rational(1,2)*k*xl**2+m*g*xl+sp.Rational(3,2)*k*(xl+m*g/k)**2-(sp.Rational(1,2)*k*(-m*g/k+b)**2+m*g*(-m*g/k+b))
low3_sym=min(sp.solve(E3,xl),key=lambda e:float(e.subs(N).subs(b,bb)))
assert abs(float(low3_sym.subs(N).subs(b,bb))-low3)<1e-6 and abs(T3-float(T_sym.subs(N)))<1e-6
for bb2 in (0.2,1.5,3.0): assert abs(simulate(1.3,9.8,7.0,dd,-dd+bb2)[1]-float(T_sym.subs(N)))<1e-6   # 周期は b によらない
# (4) d=mg/(2k)
d4=m*g/(2*k); x0=x2.subs(d,d4); T0=2*sp.pi/w2; Amax=-d4-x0
# 小振幅：板から離れない
lo,Ts=simulate(1.3,9.8,7.0,float(d4.subs(N)),float((x0+0.9*Amax).subs(N)))
assert abs(Ts-float(T0.subs(N)))<1e-6
for fac in (1.2,2,5):     # 振幅が A_max をこえると周期は長くなる
    lo,Tl=simulate(1.3,9.8,7.0,float(d4.subs(N)),float((x0+fac*Amax).subs(N))); assert Tl>float(T0.subs(N))+1e-4
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:1.3,g:9.8,k:7.0,d:0.6,b:0.83},{m:0.4,g:9.8,k:2.5,d:1.1,b:0.2}]
check(__file__,[('1','x_1',x1),('1','ω_1',w1),('1','x_2',x2),('1','ω_2',w2),
  ('2','(a) v',vE),('2','(b) 最下点の位置',low_sym),('2','(c) T',T_sym),
  ('3','最下点の位置',low3_sym),('4','(a) x_0',x0),('4','(a) T_0',T0),('4','(b) A_max',Amax)],vals=vals)

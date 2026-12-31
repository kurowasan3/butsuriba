# 台から飛び出し壁ではね返る小球：台の上は運動方程式（曲面は円弧で近似せず、高さだけで決まることを
# 別の曲面2つで数値積分して確かめる）、空中は solve_ivp で壁・床とのイベントを追う
import numpy as np
from scipy.integrate import solve_ivp
def slide(g,h,shape):
    # 曲面 y=f(x)（x:0→1 で h→0）上の質点。拘束付きの運動方程式 x''=-(g+f''x'^2)f'/(1+f'^2) を積分
    f,fp,fpp={'cos':(lambda x:h*(1+np.cos(np.pi*x))/2,lambda x:-h*np.pi*np.sin(np.pi*x)/2,lambda x:-h*np.pi**2*np.cos(np.pi*x)/2),
              'quad':(lambda x:h*(1-x)**2,lambda x:-2*h*(1-x),lambda x:2*h+0*x)}[shape]
    rhs=lambda t,y:[y[1],-(g+fpp(y[0])*y[1]**2)*fp(y[0])/(1+fp(y[0])**2)]
    ev=lambda t,y:y[0]-1; ev.terminal=True
    s=solve_ivp(rhs,[0,100],[1e-9 if shape=='cos' else 0,0],events=ev,rtol=1e-12,atol=1e-14,max_step=1e-3)
    x,u=s.y[:,-1]; return abs(u)*np.sqrt(1+fp(x)**2)
def fly(g,h,H,D,e,shape='cos'):
    v=slide(g,h,shape)
    ev=lambda t,y:y[0]-D; ev.terminal=True; fl=lambda t,y:y[1]; fl.terminal=True
    s=solve_ivp(lambda t,y:[y[2],y[3],0,-g],[0,100],[0,H,v,0],events=[ev,fl],rtol=1e-12,atol=1e-14)
    hit=len(s.t_events[0])>0; yw=s.y[1,-1]
    if not hit: return v,False,None,None
    s2=solve_ivp(lambda t,y:[y[2],y[3],0,-g],[0,100],[D,yw,-e*s.y[2,-1],s.y[3,-1]],events=[fl],rtol=1e-12,atol=1e-14)
    return v,True,yw,D-s2.y[0,-1]
print(fly(9.8,0.4,0.9,0.4,0.5),fly(9.8,0.4,0.9,0.4,0.5,'quad'))
r=fly(9.8,0.4,0.9,0.4,0.5); assert abs(r[2]-0.80)<1e-6 and abs(r[3]-0.40)<1e-6     # 壁から F までの距離 D と一致 → e=0.50
assert fly(9.8,0.4,0.9,1.21,0.5)[1] is False and fly(9.8,0.4,0.9,1.19,0.5)[1] is True   # 条件 D<2√(hH)=1.2
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(g=9.8,h=0.4,H=0.9,D=0.4,e=0.5),dict(g=9.8,h=0.25,H=1.3,D=0.7,e=0.8)]
from scipy.optimize import brentq
eF=brentq(lambda e:fly(9.8,0.4,0.9,0.4,e)[3]-0.4,0.1,1.0,xtol=1e-12)
check(__file__,[('1','v',lambda s:slide(s['g'],s['h'],'quad')),('2','壁に当たる点の高さ',lambda s:fly(**s)[2]),('3','距離',lambda s:fly(**s)[3]),
 ('4','高さの値',lambda s:fly(9.8,0.4,0.9,0.4,0.5)[2]),('4','e',lambda s:eF)],vals=sets,tol=1e-6)

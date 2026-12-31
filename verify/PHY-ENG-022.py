# PHY-ENG-022: 回転する L 字管のポンプ。管内の水柱の運動を数値積分して定常の速さを求め，トルクから仕事率を出す
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
def run(rho,s,om,R,g,h,p0):
    # 管に沿って長さ h+R の水柱（速さ一様 u）．回転系の運動方程式：
    # (h+R) du/dt = [(p0) - (p0)]/rho - g h + om^2 R^2/2 - u^2/2  （入口は水槽の静水圧から動圧を引いた値）
    f=lambda t,y:[(-g*h+om**2*R**2/2-y[0]**2/2)/(h+R)]
    sol=solve_ivp(f,[0,400],[0.0],rtol=1e-11,atol=1e-12)
    u=sol.y[0,-1]
    mdot=rho*s*u
    torque=mdot*(om*R)*R          # 角運動量の流出
    P=torque*om
    V=np.hypot(u,om*R)
    pe=p0-rho*g*h+0.5*rho*om**2*R**2   # 回転系の静水圧（ふたを閉じたとき）を数値積分で
    zs=np.linspace(0,h,2001); rs=np.linspace(0,R,2001)
    p=p0-np.trapezoid(np.full_like(zs,rho*g),zs)+np.trapezoid(rho*om**2*rs,rs)
    assert abs(p-pe)<1e-6*abs(pe)
    return dict(u=u,V=V,P=P,eta=mdot*g*h/P,pe=p)
from scipy.optimize import brentq
sets=[dict(rho=1000.,s=2e-4,ω=9.0,R=0.6,g=9.8,h=1.2,p_0=1.0e5),dict(rho=900.,s=5e-4,ω=14.0,R=0.4,g=9.8,h=0.9,p_0=1.0e5)]
key=lambda k:(lambda v: run(v['rho'],v['s'],v['ω'],v['R'],v['g'],v['h'],v['p_0'])[k])
omin=lambda v: brentq(lambda o: v['p_0']-v['rho']*v['g']*v['h']+0.5*v['rho']*o**2*v['R']**2-v['p_0'],1e-6,1e3)
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
vals=[{**v,'u':run(v['rho'],v['s'],v['ω'],v['R'],v['g'],v['h'],v['p_0'])['u']} for v in sets]
check(__file__,[('1','p_e',key('pe')),('2','ωの下限',omin),('3','u',key('u')),('3','V',key('V')),('4','P',key('P')),('5','η',key('eta')),('5','η の上限',lambda v:max(run(v['rho'],v['s'],o,v['R'],v['g'],v['h'],v['p_0'])['eta'] for o in [omin(v)*1.000001]))],vals=vals,tol=1e-5)

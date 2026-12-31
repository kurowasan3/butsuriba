# PHY-MOM-049: 段差の角に当たる車輪。ベクトルで撃力を求め，角のまわりの運動を数値積分して条件を探す
import numpy as np, sys, pathlib
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
def impact(r,h,v0,M=1.0):
    C=np.array([0.0,r]); E=np.array([np.sqrt(r*r-(r-h)**2),h])
    n=(C-E)/np.linalg.norm(C-E)                 # E→C の単位ベクトル
    v=np.array([v0,0.0])
    J=-np.dot(v,n)*n*M                          # EC 方向の速度成分を 0 にする力積（E→C の向き）
    v1=v+J/M
    return v1,np.linalg.norm(J),C,E
def climb(r,h,v0,g):
    v1,J,C,E=impact(r,h,v0)
    th0=np.arctan2(C[0]-E[0],C[1]-E[1])         # 鉛直からの角（負：C は E の左上）
    om0=np.linalg.norm(v1)/r                    # θ は増える向き（時計回り）
    def f(t,y): th,om=y; return [om, g/r*np.sin(th)]
    top=lambda t,y: y[0]; top.terminal=True; top.direction=1
    stopev=lambda t,y: y[1]; stopev.terminal=True; stopev.direction=-1
    s=solve_ivp(f,[0,100],[th0,om0],events=[top,stopev],rtol=1e-11,atol=1e-13,max_step=0.01)
    N=g*np.cos(s.y[0])-r*s.y[1]**2              # 単位質量あたりの抗力
    return len(s.t_events[0])>0, N.min()
def vmin(r,h,g): return brentq(lambda v: 0.5 if climb(r,h,v,g)[0] else -0.5, 1e-3, 100, xtol=1e-12)
def vmax(r,h,g): return brentq(lambda v: climb(r,h,v,g)[1], vmin(r,h,g)*0.5+1e-6 if False else 1e-3, 100, xtol=1e-12)
sets=[dict(r=0.5,h=0.1,g=9.8,v_0=3.0,M=1.0),dict(r=0.3,h=0.08,g=9.8,v_0=1.7,M=1.0)]
def frac(s):
    v1,_,_,_=impact(s['r'],s['h'],s['v_0']); return 1-np.dot(v1,v1)/s['v_0']**2
# h の上限：最小と最大が一致する h
hup=lambda s: brentq(lambda hh: vmax(s['r'],hh,s['g'])-vmin(s['r'],hh,s['g']),0.05*s['r'],0.6*s['r'],xtol=1e-10)
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
check(__file__,[('1','v_1',lambda s:np.linalg.norm(impact(s['r'],s['h'],s['v_0'])[0])),('2','力積の大きさ',lambda s:impact(s['r'],s['h'],s['v_0'])[1]),('2','割合',frac),
 ('3','v_0の最小値',lambda s:vmin(s['r'],s['h'],s['g'])),('4','v_0の最大値',lambda s:vmax(s['r'],s['h'],s['g'])),('4','hの上限',hup),
 ('5','v_0の最小値',lambda s:vmin(s['r'],s['r']/4,s['g'])),('5','v_0の最大値',lambda s:vmax(s['r'],s['r']/4,s['g']))],vals=sets,tol=2e-5)

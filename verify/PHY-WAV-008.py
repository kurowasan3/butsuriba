# P44-1 つるした重いロープを伝わる横波パルス
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp, quad
y,L,g,m,t=sp.symbols('y L g m t',positive=True)   # m = M/rho
# 次元解析 v = T^a rho^b : [N]=kg m s^-2, [rho]=kg/m
a_,b_=sp.symbols('a b'); sol=sp.solve([a_+b_, a_-b_-1+0, ],[a_,b_])  # kg: a+b=0, m: a-b=1, s: -2a=-1
print('exponents',sp.solve([a_+b_, a_-b_-1, -2*a_+1],[a_,b_]))
v=sp.sqrt(g*y)
T0=sp.integrate(1/v,(y,0,L)); print('t bottom->top',sp.simplify(T0))
# 下端から: dy/dt = sqrt(g y) -> y = g t^2/4
print('ode check', sp.simplify(sp.diff(g*t**2/4,t)-sp.sqrt(g*g*t**2/4)))
# 上端からのパルス sqrt(y)=sqrt(L)-sqrt(g)t/2, 出会い
tm=sp.solve(sp.Eq(sp.sqrt(g)*t/2, sp.sqrt(L)-sp.sqrt(g)*t/2),t)[0]
print('meet t',tm,' y',sp.simplify((g*tm**2/4)))
# おもり付き
vM=sp.sqrt(g*(y+m)); TM=sp.simplify(sp.integrate(1/vM,(y,0,L))); print('with M',TM)
mm=sp.solve(sp.Eq(TM, T0/2),m); print('half time m=',mm)
print('limit', sp.limit(TM*sp.sqrt(m),m,sp.oo))
# 数値：L=10,g=9.8
Lv,gv=10.0,9.8
print('numeric T0',quad(lambda yy:1/np.sqrt(gv*yy),0,Lv)[0], 2*np.sqrt(Lv/gv))
# 離散化した鎖（N個の質点）で横波パルスの到達を数値シミュレーション
N=400; dy=Lv/N; rho=1.0
ypos=(np.arange(N)+0.5)*dy          # 質点の高さ（下端から）
Tseg=rho*gv*np.arange(1,N)*dy        # 質点 i と i+1 の間の張力（その下の質量×g）
def rhs(tt,s):
    x=s[:N]; vx=s[N:]
    f=np.zeros(N)
    dx=np.diff(np.append(x,0.0))     # 上端（i=N）は固定 x=0
    Tall=np.append(Tseg, rho*gv*N*dy)
    force=Tall*dx/dy
    f+=force; f[1:]-=force[:-1]
    return np.concatenate([vx,f/(rho*dy)])
# 上端付近に狭いパルス（下向き）を置き，下端到達時刻を見る -> 2 sqrt(L/g) と比較
x0=np.exp(-((ypos-9.5)/0.12)**2)*1e-3
v0=np.zeros(N)
# 下向きに進む成分だけにする: 速度 = +v dx/dy (下向き進行)
vloc=np.sqrt(gv*ypos); v0=vloc*np.gradient(x0,dy)
sol=solve_ivp(rhs,(0,2.2),np.concatenate([x0,v0]),max_step=2e-3,t_eval=np.linspace(0,2.2,111))
peaks=[(tt,ypos[np.argmax(np.abs(sol.y[:N,i]))]) for i,tt in enumerate(sol.t)]
# 解析: 上端付近 y0=9.5 から下向き: sqrt(y)=sqrt(9.5)-sqrt(g) t/2
for tt,yp in peaks[::10]:
    an=(np.sqrt(9.5)-np.sqrt(gv)*tt/2)**2 if np.sqrt(9.5)-np.sqrt(gv)*tt/2>0 else 0
    print('t=%.2f sim peak y=%.2f analytic %.2f'%(tt,yp,an))

# 登録した答えとの照合（ロープの小片の運動方程式から波の速さを、下にある部分の重さの和から張力を出し、伝わる時間を数値で積分する）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _v(S_,mu_,k_=1.7,h_=1e-3):                 # 正弦波の山の小片（長さ h_/k_）にはたらく張力の合力から角振動数を出し、波の速さ ω/k にする
    d_=h_/k_; return np.sqrt(S_*2*(1-np.cos(h_))/(mu_*d_*d_))/k_
def _T(y_,s,M_): return M_*s['g']+quad(lambda q:s['rho']*s['g'],0,y_)[0]                  # 高さ y_ の張力＝下にあるものの重さ
def _time(a_,b_,s,M_=0.): return quad(lambda q:2*q/_v(_T(q*q,s,M_),s['rho']),np.sqrt(a_),np.sqrt(b_),epsabs=1e-12,epsrel=1e-11)[0]   # 高さ a_→b_（y=q² と置く）
def _y(t_,s): return brentq(lambda y_:_time(0,y_,s)-t_,1e-9*s['L'],s['L'],xtol=1e-13)    # 下端から出たパルスの高さ
def _meet(s): return brentq(lambda y_:_time(0,y_,s)-_time(y_,s['L'],s),1e-6*s['L'],s['L'],xtol=1e-13)    # 上端から下りるパルスは L→y_ を同じ速さで通る
def _half(s): return brentq(lambda M_:_time(0,s['L'],s,M_)-_time(0,s['L'],s)/2,1e-3*s['rho']*s['L'],50*s['rho']*s['L'],xtol=1e-13)
_e=lambda i:(np.log(_v(*[3.1 if j==i else 1.3 for j in (0,1)])/_v(1.3,1.3))/np.log(3.1/1.3))  # S か ρ だけを変えたときの v のべき
_dim=np.linalg.lstsq(np.array([[1,1],[1,-1],[-2,0]]),np.array([0,1,-1]),rcond=None)[0]          # kg・m・s の指数の連立（3式2未知数）
assert np.allclose(_dim,[_e(0),_e(1)]) and np.allclose(np.array([[1,1],[1,-1],[-2,0]])@_dim,[0,1,-1])
_sets=[dict(g=9.8,L=2.3,rho=.37,M=.61,y=1.1,t=.71),dict(g=3.7,L=.83,rho=1.9,M=.29,y=.31,t=.53)]
check(__file__, [('1','p',_dim[0]),('1','q',_dim[1]),('2','v',lambda s:_v(_T(s['y'],s,0.),s['rho'])),('2','y',lambda s:_y(s['t'],s)),
                 ('2','t_1',lambda s:_time(0,s['L'],s)),('3','下端からの高さ',_meet),('4','時間',lambda s:_time(0,s['L'],s,s['M'])),('4','M',_half)], vals=_sets)
_tex=[('3 すれ違う時刻',_time(0,_meet(s),s),np.sqrt(s['L']/s['g'])) for s in _sets]                     # 名前、計算、答え
_tex+=[('4 M が大きいときの時間',_time(0,s['L'],s,1e7*s['rho']*s['L']),s['L']*np.sqrt(s['rho']/(1e7*s['rho']*s['L']*s['g']))) for s in _sets]
for _n,_p,_a in _tex: assert abs(_p-_a)<=1e-6*abs(_a),(_n,_p,_a)
for tt,yp in peaks:                              # 上の質点の鎖のシミュレーション（山の位置）とも、下端で反射する前は一致
    if tt<=1.6: assert abs(yp-(np.sqrt(9.5)-np.sqrt(gv)*tt/2)**2)<.08,(tt,yp)
print('PHY-WAV-008：記述の式・数値',len(_tex),'個と一致')

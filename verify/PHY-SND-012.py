# J080-1: string tension via hanging mass in accelerating / coasting train; beats with tuning fork
import sympy as sp, numpy as np
M,g,a,L,rho,f0,n,beta=sp.symbols('M g a L rho f0 n beta',positive=True)
fs=sp.sqrt(M*g/rho)/(2*L)
# equilibrium of hanging mass in train frame: T vector balances M g_eff, g_eff=(−a, −g) -> T=M sqrt(g^2+a^2)
T=M*sp.sqrt(g**2+a**2); fa=sp.sqrt(T/rho)/(2*L)
ratio=sp.simplify(fa/fs); print('fa/fs=',ratio)
asol=sp.solve(sp.Eq(ratio,(f0+n)/(f0-n)),a); print('a=',[sp.simplify(x) for x in asol])
# incline coasting frictionless: train accel g sin(beta) down slope, g_eff = g - a_train -> magnitude g cos(beta)
gv=sp.Matrix([0,-g]); acc=g*sp.sin(beta)*sp.Matrix([sp.cos(beta),-sp.sin(beta)])
geff=gv-acc; print('|g_eff|=',sp.simplify(sp.sqrt(geff.dot(geff))))
fb=(f0-n)*sp.sqrt(sp.cos(beta)); print('beats on slope=',f0-fb)
# numeric example
vals={f0:440,n:4,g:9.8}
print('a numeric',[x.subs(vals).evalf() for x in asol])
# check that beats go through zero when a increases from 0 (frequency passes f0)

# 登録した答えとの照合（採点欄が無いので、答えの式・数値を表にして比べる）。張力は、地面から見た運動方程式を数値積分して求める
from scipy.integrate import solve_ivp
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq
def _S(M_,g_,ax,az):                                  # 加速度 (ax,az) で動く滑車から、かたいばねとみなした糸でおもりをつるし、揺れがおさまった後の張力と向き
    k_,c_,l_=60*M_*g_,1.6*M_*np.sqrt(g_),1.          # c_ は列車に対する速度に比例する抵抗
    def F(t,y):
        d=y[:2]-.5*np.array([ax,az])*t*t; w=y[2:]-np.array([ax,az])*t; r=np.hypot(*d)   # 滑車から見た位置・速度
        return np.r_[y[2:],(-k_*(r-l_)*d/r-c_*w)/M_-np.array([0,g_])]
    T_=20/np.sqrt(g_); y=solve_ivp(F,[0,T_],[.1,-1.,0,0],method='LSODA',rtol=1e-9,atol=1e-10).y[:,-1]; d=y[:2]-.5*np.array([ax,az])*T_**2
    return k_*(np.hypot(*d)-l_),d/np.hypot(*d)
_N=2000; _w0=eigh_tridiagonal(np.full(_N-1,2.),np.full(_N-2,-1.),select='i',select_range=(0,0),eigvals_only=True)[0]   # 両端を固定した弦を N 等分したときの、いちばん低い固有値
_f=lambda S_,L_,r_:np.sqrt(_w0*S_/r_)*_N/L_/(2*np.pi)  # 基本振動の振動数
_tex=[]; _sl=lambda g_,b_:(g_*np.sin(b_)*np.cos(b_),-g_*np.sin(b_)**2)                       # なめらかな坂を下る加速度（大きさ g sinβ）の水平・鉛直成分
def _case(M_,g_,L_,r_,n_,b_):
    f1=_f(_S(M_,g_,0,0)[0],L_,r_); up=_f(_S(M_*1.0001,g_,0,0)[0],L_,r_)
    f0_=[x for x in (f1-n_,f1+n_) if abs(up-x)<n_]; assert len(f0_)==1; f0_=f0_[0]           # おもりを重くしてうなりが減るおんさは1つ
    bt=lambda ax,az:abs(_f(_S(M_,g_,ax,az)[0],L_,r_)-f0_)
    s_=np.linspace(.02,1.,25)*g_; h=[bt(x,0)-n_ for x in s_]; z=[i for i in range(24) if h[i]*h[i+1]<0]; assert len(z)==1    # うなりが n に戻る加速度は1つ
    a_=brentq(lambda x:bt(x,0)-n_,s_[z[0]],s_[z[0]+1],xtol=1e-7)
    assert min(h)<-.5*n_ and _f(_S(M_,g_,a_,0)[0],L_,r_)>f0_                                # 途中でうなりが減り、おんさより高い音になっている
    S5,e=_S(M_,g_,*_sl(g_,b_)); assert abs(e@[np.cos(b_),-np.sin(b_)])<1e-3                 # 糸は線路の面に垂直
    assert _S(M_,g_,a_,0)[1][0]<0<_S(M_,g_,-a_,0)[1][0]                                    # 加速で後ろ、減速で前に傾く
    return f0_,f1,a_,bt(-a_,0),bt(*_sl(g_,b_)),bt(0,0)
for M_,g_,L_,r_,n_,b_ in [(1.7,9.3,.61,.0031,3.7,.31),(.83,3.9,.37,.0017,2.9,.53)]:
    f0_,f1,a_,b4,b5,b6=_case(M_,g_,L_,r_,n_,b_)
    _tex+=[('1 f1',f1,np.sqrt(M_*g_/r_)/(2*L_),1e-5),('2 f1',f1,f0_-n_,1e-9),('3 a',a_,g_*np.sqrt(((f0_+n_)/(f0_-n_))**4-1),1e-4),
           ('4 うなり',b4,n_,1e-4),('5 うなり',b5,f0_-(f0_-n_)*np.sqrt(np.cos(b_)),1e-4),('5 一定の速さ',b6,n_,1e-4)]
# 数値：f0=440、n=2.0 になる弦（線密度を合わせる）で同じ計算をする
_rn=(.5/438)**2*9.8/.25; _rn*=(_f(9.8,.5,_rn)/438)**2
_F0,_F1,_a3,_b4,_b5,_b6=_case(1.,9.8,.5,_rn,2.0,np.arccos(.980)); assert abs(_F0-440)<1e-6*440
_2=lambda z:float(f'{z:.1e}')
_tex+=[('3 a の値',_2(_a3),1.9,1e-9),('5 うなりの値',_2(_b5),6.4,1e-9)]
for _m,_c,_a,_e in _tex: assert abs(_c-_a)<=_e*abs(_a),(_m,_c,_a)                            # 名前、計算、答え、ずれの範囲
print('丸める前',_a3,_b5,_b4,_b6); print('PHY-SND-012：答えの式・数値',len(_tex),'個と一致')

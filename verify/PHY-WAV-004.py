# M65-1: composite string rho (length l) + 4rho (length l/2), both ends fixed, tension S
import numpy as np, sympy as sp
from scipy.optimize import brentq
from scipy.linalg import eigh
l=1.0; S=1.0; rho=1.0
v1=np.sqrt(S/rho); v2=np.sqrt(S/(4*rho)); l1=l; l2=l/2
print("transit times",l1/v1,l2/v2)
# exact eigen condition from continuity of y and y'
def D(f):
    k1=2*np.pi*f/v1; k2=2*np.pi*f/v2
    return k2*np.sin(k1*l1)*np.cos(k2*l2)+k1*np.cos(k1*l1)*np.sin(k2*l2)
fs=np.linspace(1e-3,2.6,26001); vals=D(fs); roots=[]
for i in range(len(fs)-1):
    if vals[i]*vals[i+1]<0: roots.append(brentq(D,fs[i],fs[i+1]))
print("roots/(v1/4l)",[r/(v1/(4*l)) for r in roots])
# finite-difference independent check
N=1500; L=l1+l2; x=np.linspace(0,L,N+1); dx=x[1]-x[0]
xi=x[1:-1]; mu=np.where(xi<l1,rho,4*rho); mu[np.isclose(xi,l1)]=2.5*rho
K=(np.diag(2*np.ones(N-1))-np.diag(np.ones(N-2),1)-np.diag(np.ones(N-2),-1))*S/dx**2
w2,vec=eigh(K,np.diag(mu))
f_fd=np.sqrt(w2[:6])/(2*np.pi); print("FD f/(v1/4l)",f_fd/(v1/(4*l)))
for j in range(4):
    y=vec[:,j]; iB=np.argmin(abs(xi-l1))
    A1=np.max(abs(y[xi<l1])); A2=np.max(abs(y[xi>l1]))
    print("mode",j+1,"yB/A1=%.3f"%(y[iB]/A1 if A1 else 0),"A2/A1=%.3f"%(A2/A1))
# symbolic: equal transit -> tan(theta)(1/k1+1/k2)=0
th=sp.symbols('theta')
print(sp.simplify((sp.Rational(1,1)*sp.tan(th)+sp.tan(th)/2)))
# (5) M_max = 16 rho l^2 f0^2 / g

# 登録した答えとの照合（弦の運動方程式を A から C へ数値で積分し、C が節になる振動数を走査で全部探す。波長の条件や共振の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def _v(S_,mu_,k_=1.7,h_=1e-3):                 # 正弦波の山の小片（長さ h_/k_）にはたらく張力の合力から角振動数を出し、波の速さ ω/k にする
    d_=h_/k_; return np.sqrt(S_*2*(1-np.cos(h_))/(mu_*d_*d_))/k_
_N=1024
def _step(f_,S_,mu_,len_):                     # 変位 y と張力の横成分 S y' を長さ len_/_N だけ進める行列（4次のルンゲ・クッタ）
    a_=np.array([[0,1/S_],[-mu_*(2*np.pi*f_)**2,0]])*len_/_N; e_=np.eye(2); return e_+a_@(e_+a_/2@(e_+a_/3@(e_+a_/4)))
def _yC(f_,S_,ro_,l_): return (np.linalg.matrix_power(_step(f_,S_,4*ro_,l_/2),_N)@np.linalg.matrix_power(_step(f_,S_,ro_,l_),_N)@[0,1.])[0]
def _yU(f_,S_,ro_,len_): return (np.linalg.matrix_power(_step(f_,S_,ro_,len_),_N)@[0,1.])[0]     # 一様な弦の右端の変位
def _roots(f,xs):
    y_=[f(x_) for x_ in xs]; return [brentq(f,p,q,xtol=1e-14,rtol=1e-13) for p,q,c,d in zip(xs,xs[1:],y_,y_[1:]) if c*d<0]
def _amp(y_):                                  # 弦の上の |y| の最大（途中の山は放物線で補う）
    i=int(np.argmax(np.abs(y_)))
    if i in (0,len(y_)-1): return abs(y_[i])
    a_,b_,c_=np.abs(y_[i-1:i+2]); return b_-(a_-c_)**2/(8*(a_-2*b_+c_))
def _mode(f_,S_,ro_,l_):                       # (弦2の振幅/弦1の振幅, |B の変位|/弦1の振幅)
    s_=np.array([0,1.]); y_=[[],[]]
    for j_,(mu_,len_) in enumerate(((ro_,l_),(4*ro_,l_/2))):
        P_=_step(f_,S_,mu_,len_); y_[j_].append(s_[0])
        for _ in range(_N): s_=P_@s_; y_[j_].append(s_[0])
    a_,b_=map(np.array,y_); A_=_amp(a_); return _amp(b_)/A_,abs(a_[-1])/A_
_sets=[dict(S=2.3,rho=.71,l=1.37,f_0=1.9,g=9.8),dict(S=.83,rho=1.9,l=.59,f_0=.67,g=3.7)]
_p=lambda s:(s['S'],s['rho'],s['l'])
_tex=[]; _r2=[]; _r3=[]; _Lu=[]; _Mx=[]        # _tex：名前、計算、答え
for _s in _sets:
    _S,_ro,_l=_p(_s); _u=np.sqrt(_S/_ro)/_l      # 振動数の単位
    _f=_roots(lambda f_:_yC(f_,_S,_ro,_l),_u*np.linspace(.0113,2.3,300)); _md=[_mode(f_,_S,_ro,_l) for f_ in _f]
    assert len(_f)==9 and all(m_[1]<1e-6 or abs(m_[1]-1)<1e-6 for m_ in _md)   # B は必ず節か腹
    _nd=[(f_,m_[0]) for f_,m_ in zip(_f,_md) if m_[1]<1e-6]; _an=[(f_,m_[0]) for f_,m_ in zip(_f,_md) if m_[1]>=1e-6]
    _tex+=[(f'2 f (n={n_})',f_,n_/(2*_l)*np.sqrt(_S/_ro)) for n_,(f_,_) in enumerate(_nd,1)]+[(f'3 f (m={m_})',f_,(2*m_-1)/(4*_l)*np.sqrt(_S/_ro)) for m_,(f_,_) in enumerate(_an,1)]
    assert len(_nd)==4 and len(_an)==5
    assert np.ptp([a_ for _,a_ in _nd])<1e-6 and np.ptp([a_ for _,a_ in _an])<1e-6
    _r2.append(_nd[0][1]); _r3.append(_an[0][1])
    _L=_roots(lambda q_:_yU(_f[0],_S,_ro,q_),_l*np.linspace(.0217,3.9,90))[0]    # (4) 最低振動数で両端が節になる最短の一様な弦。残りの振動数の列も一致
    assert np.allclose(_roots(lambda f_:_yU(f_,_S,_ro,_L),_u*np.linspace(.0113,2.3,300)),_f,rtol=1e-7); _Lu.append(_L)
    _m0=_ro*(_l*_s['f_0'])**2/_s['g']; _ms=_roots(lambda M_:_yC(_s['f_0'],M_*_s['g'],_ro,_l),_m0*np.geomspace(.3,1e5,500))
    assert len(_ms)==7; _Mx.append(_ms[-1]); _q=_mode(_s['f_0'],_ms[-1]*_s['g'],_ro,_l)     # (5) 最大の M。それより上に共振は無い
    _w=[_v(_ms[-1]*_s['g'],mu_)/_s['f_0'] for mu_ in (_ro,4*_ro)]
    _tex+=[('5 弦1の長さ/波長',_l/_w[0],1/4),('5 弦2の長さ/波長',_l/2/_w[1],1/4),('5 B の変位/弦1の振幅',_q[1],1),('5 両側の振幅の比',_q[0],1)]
_at=lambda lst:(lambda s:lst[next(i for i,q_ in enumerate(_sets) if all(q_[k_]==s[k_] for k_ in q_))])      # 値の組ごとの計算値
check(__file__, [('1','v_1',lambda s:_v(s['S'],s['rho'])),('1','v_2',lambda s:_v(s['S'],4*s['rho'])),
                 ('1','t_1',lambda s:s['l']/_v(s['S'],s['rho'])),('1','t_2',lambda s:s['l']/2/_v(s['S'],4*s['rho'])),
                 ('2','腹の振幅は何倍か',_at(_r2)),('3','腹の振幅は何倍か',_at(_r3)),('4','弦の長さ',_at(_Lu)),('5','M',_at(_Mx))], vals=_sets)
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a),(_n,_c,_a)
assert len(roots)==10 and np.allclose(np.array(roots)*4*l/v1,np.arange(1,11)) and np.allclose(f_fd*4*l/v1,np.arange(1,7),rtol=1e-4)   # 上の2つの計算とも一致
print('PHY-WAV-004：記述の式・数値',len(_tex),'個と一致')

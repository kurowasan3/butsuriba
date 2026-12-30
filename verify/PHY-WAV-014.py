# K20093-1 検証：浅い水のくさび形波面と深い水のケルビン角
import sympy as sp
import numpy as np

V, c, g, k, dk, t, phi = sp.symbols('V c g k Delta_k t phi', positive=True)

# (1) 浅い水: sin(theta)=c/V （素元波の包絡線）  数値で確認
Vn, cn = 2.0, 1.0
ang = []
for tau in np.linspace(0.01, 1, 200):          # tau 前に P=(−V tau,0) で出た素元波, 船は原点
    # 船(原点)からこの円への接線の角 = asin(c tau / (V tau))
    ang.append(np.arcsin(cn*tau/(Vn*tau)))
print('shallow: half angle', np.degrees(max(ang)), ' asin(c/V)=', np.degrees(np.arcsin(cn/Vn)))

# (2) 群速度: omega = sqrt(g k)
w = sp.sqrt(g*k)
vg = sp.limit((w.subs(k, k+dk) - w.subs(k, k-dk))/(2*dk), dk, 0)
cph = w/k
print('vg/c =', sp.simplify(vg/cph))

# 数値: 2波の重ね合わせの包絡線の移動速度
gn = 9.8; k0 = 1.0; d = 0.02
w1 = np.sqrt(gn*(k0+d)); w2 = np.sqrt(gn*(k0-d))
print('numeric envelope speed', (w1-w2)/(2*d), ' c/2 =', np.sqrt(gn/k0)/2)

# (3) 定常条件 c = V cos(phi) → 波長
lam = 2*sp.pi*(V*sp.cos(phi))**2/g
print('lambda(phi) =', lam)
# check: c(lam)=sqrt(g lam/2pi)
print('check c:', sp.simplify(sp.sqrt(g*lam/(2*sp.pi)) - V*sp.cos(phi)))

# (4) エネルギーの位置 Q = P + (V t cos(phi)/2)(cos phi, sin phi), P=原点 → 円
X = V*t*sp.cos(phi)**2/2; Y = V*t*sp.cos(phi)*sp.sin(phi)/2
print('circle check:', sp.simplify((X - V*t/4)**2 + Y**2 - (V*t/4)**2))

# (5) 船 S=(V t,0) から見た最大角 → asin(1/3)
Vn = 1.0
best = 0; bestphi = None
for tt in [0.5, 1.0, 3.0]:
    ph = np.linspace(-np.pi/2+1e-6, np.pi/2-1e-6, 200001)
    Xn = Vn*tt*np.cos(ph)**2/2; Yn = Vn*tt*np.cos(ph)*np.sin(ph)/2
    a = np.arctan2(np.abs(Yn), Vn*tt - Xn)
    i = np.argmax(a)
    if a[i] > best:
        best = a[i]; bestphi = ph[i]
print('wake half angle (deg)', np.degrees(best), ' asin(1/3)=', np.degrees(np.arcsin(1/3)))
print('phi at edge (deg)', np.degrees(abs(bestphi)), ' atan(1/sqrt2)=', np.degrees(np.arctan(1/np.sqrt(2))))
print('cos^2 phi_edge', np.cos(bestphi)**2, ' lambda_edge factor (×V^2/g)', 2*np.pi*np.cos(bestphi)**2, 4*np.pi/3)
# 境界上の点 T の S からの距離 / (V t) = 1/sqrt2

# 登録した答えとの照合（素元波の届いた範囲、波のかたまりの移動、船から見た位相の静止から数値で出す。答えの公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, minimize_scalar
def _wedge(V_,c_):                             # (1) 船が原点にいるとき、後方 X=−1 で素元波（τ 前に −Vτ から出た半径 cτ の円）が届いている最大の Y から、くさびの角の sin
    y2=lambda ta:(c_*ta)**2-(V_*ta-1)**2; r=minimize_scalar(lambda ta:-y2(ta),bounds=(0,1/(V_-c_)),method='bounded',options=dict(xatol=1e-12)); return np.sin(np.arctan(np.sqrt(-r.fun)))
_om=lambda k_,g_:np.sqrt(g_*k_)
_vg=lambda k_,g_,e=1e-4:(_om(k_*(1+e),g_)-_om(k_*(1-e),g_))/(2*e*k_)                # (2) Δω/Δk
def _still(V_,g_,ph):                          # (3) 向き ph の波の位相 k(Xcosφ+Ysinφ)−ωt が、X=X'+Vt とおいたとき t によらない波数
    return brentq(lambda k_:k_*V_*np.cos(ph)-_om(k_,g_),1e-3*g_/V_**2,1e9*g_/V_**2,xtol=1e-14,rtol=1e-15)
def _Q(V_,g_,ph,t_):                           # (4) P を原点とした Q
    k_=_still(V_,g_,ph); r=_vg(k_,g_)*t_; return np.array([r*np.cos(ph),r*np.sin(ph)])
def _circ(p,q,r):                              # 3点を通る円の (中心, 半径)
    M=2*np.array([q-p,r-p]); c_=np.linalg.solve(M,[q@q-p@p,r@r-p@p]); return c_,np.hypot(*(c_-p))
def _edge(V_,g_,t_=1.):                        # (5) S から見た Q の角が最大になる φ と、その角。φ は −90°〜90° を走査
    a_=lambda ph:(lambda q:np.arctan2(q[1],V_*t_-q[0]))(_Q(V_,g_,ph,t_)); G=np.linspace(-1.55,1.55,125); v=[a_(p) for p in G]; i,j=int(np.argmax(v)),int(np.argmin(v)); assert abs(G[i]+G[j])<1e-9
    f=lambda p:a_(p+1e-3)-a_(p-1e-3); ph=brentq(f,G[i-1],G[i+1],xtol=1e-13); return ph,a_(ph)
_sets=[dict(V=3.7,c=1.6,g=9.3,phi=.47,t=2.9),dict(V=.88,c=.53,g=1.7,phi=-1.12,t=6.1)]
_vgc=lambda s:_vg(s['g']/s['c']**2,s['g'])                                       # 位相速度が c の波（ω/k=c となる k）の群速度
assert all(abs(_om(s['g']/s['c']**2,s['g'])/(s['g']/s['c']**2)-s['c'])<1e-12 for s in _sets)
_kk=lambda s:_still(s['V'],s['g'],s['phi'])
_cr=lambda s:_circ(*[_Q(s['V'],s['g'],p,s['t']) for p in (-1.1,.2,.8)])
_ed=[_edge(s['V'],s['g']) for s in _sets]; assert abs(_ed[0][1]-_ed[1][1])<1e-9        # α は V（と g）によらない
_kE=lambda s:_still(s['V'],s['g'],_edge(s['V'],s['g'])[0])
check(__file__, [('1','sin(θ)',lambda s:_wedge(s['V'],s['c'])),('2','v_G',_vgc),('3','c',lambda s:_om(_kk(s),s['g'])/_kk(s)),('3','λ',lambda s:2*np.pi/_kk(s)),
                 ('4','円の半径',lambda s:_cr(s)[1]),('5','sin(α)',lambda s:np.sin(_edge(s['V'],s['g'])[1])),('5','tan|φ|',lambda s:np.tan(abs(_edge(s['V'],s['g'])[0]))),('5','λ',lambda s:2*np.pi/_kE(s))], vals=_sets)
# (2) 波のかたまりを実際に進めて（各波数の成分を ω=√(gk) で進める）、エネルギーの中心の速さを測る
_N=8192; _x=np.arange(_N)*.25; _kx=2*np.pi*np.fft.fftfreq(_N,.25); _y0=np.exp(-((_x-500)/60)**2)*np.exp(1j*_x)
_cen=lambda y:np.sum(_x*abs(y)**2)/np.sum(abs(y)**2)
_yt=np.fft.ifft(np.fft.fft(_y0)*np.exp(-1j*np.sqrt(9.8*abs(_kx))*300)); _pv=(_cen(_yt)-_cen(_y0))/300/np.sqrt(9.8)
_tex=[('2 かたまりの速さ/位相速度',_pv,1/2,1e-3)]
for s,(ph,al) in zip(_sets,_ed):
    V_,g_,t_=s['V'],s['g'],s['t']; c_,r_=_cr(s); T_=_Q(V_,g_,ph,t_); S_=np.array([V_*t_,0.])
    for p in np.linspace(-1.57,1.57,315): assert abs(np.hypot(*(_Q(V_,g_,p,t_)-c_))-r_)<1e-7*r_       # (4) どの φ でも同じ円の上
    assert abs(c_[1])<1e-9*r_ and abs((T_-c_)@(T_-S_))<1e-4*r_*r_                                    # 中心は PS 上、CT⊥ST
    for t2 in (.3,1.,4.): assert abs(_edge(V_,g_,t2)[1]-al)<1e-9                                     # t を変えても同じ角（くさび）
    _tex+=[('4 中心と P の距離',c_[0],V_*t_/4,1e-7),('5 CS',S_[0]-c_[0],3*V_*t_/4,1e-7),('5 ST',np.hypot(*(S_-T_)),V_*t_/np.sqrt(2),1e-5),('5 T の X',T_[0],V_*t_/3,1e-5),('5 T の Y',T_[1],V_*t_/(3*np.sqrt(2)),1e-5)]
_tex+=[('5 α の度',round(np.degrees(_ed[0][1]),1),19.5,1e-9),('5 cosα',np.cos(_ed[0][1]),2*np.sqrt(2)/3,1e-7),('5 cos^2φ',np.cos(_ed[0][0])**2,2/3,1e-5)]
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)
print('丸める前：α =',np.degrees(_ed[0][1]),'度  縁の |φ| =',np.degrees(_ed[0][0]),'度  かたまりの速さ/位相速度 =',_pv)
print('PHY-WAV-014：記述・解説の式と数値',len(_tex),'個と一致')

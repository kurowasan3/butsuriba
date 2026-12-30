# T20073-1 elementary-wave (phasor) sum for openings in a wall, far point P in direction theta
import numpy as np
import sympy as sp

w0 = 1.0                     # w0 = lambda/sin(theta)
kap = 2*np.pi/w0             # phase per unit length along the wall


def amp(intervals, N=200001):
    tot = 0j
    for lo, hi in intervals:
        if hi <= lo:
            continue
        x = np.linspace(lo, hi, N)
        tot += np.trapezoid(np.exp(1j*kap*x), x)
    return abs(tot)


A1 = amp([(0, w0/2)])
# (1),(2): A(w)/A1 = |sin(pi w/w0)|
for w in [0.1, 0.25, 0.5, 0.8, 1.0, 1.3]:
    print('w=%.2f  sim %.6f  claim %.6f' % (w, amp([(0, w)])/A1, abs(np.sin(np.pi*w/w0))))
# smallest w>0 with zero amplitude
ws = np.linspace(0.01, 1.5, 1491); As = [amp([(0, w)], 4001) for w in ws]
print('first zero near', ws[int(np.argmin(As[:1200]))])
# (3): opening [0,w0], block [p,p+h]
for p, h in [(0.0, 0.3), (0.2, 0.3), (0.55, 0.3), (0.1, 0.5), (0.3, 0.7)]:
    print('p=%.2f h=%.2f sim %.6f claim %.6f' % (p, h, amp([(0, p), (p + h, w0)])/A1, abs(np.sin(np.pi*h/w0))))
# (4): opening [0, 3w0/2], block [p, p+w0/2], 0<=p<=w0
for p in [0, 0.1, 0.25, 0.5, 0.7, 1.0]:
    print('p=%.2f sim %.6f claim 2|sin(pi p/w0)| = %.6f' % (p, amp([(0, p), (p + 0.5, 1.5)])/A1, 2*abs(np.sin(np.pi*p/w0))))
print('unblocked [0,3w0/2]:', amp([(0, 1.5)])/A1)
# symbolic check of the chord formula
x, w, k = sp.symbols('x w k', positive=True)
S = sp.integrate(sp.exp(sp.I*k*x), (x, 0, w))
print('|S|^2 simplify:', sp.simplify(sp.expand_complex(S*sp.conjugate(S)) - (2*sp.sin(k*w/2)/k)**2))
# (5) brute force: any single strip [p,p+h] inside [0,1.5] -> max amplitude
best = (0, None)
for p in np.linspace(0, 1.5, 61):
    for h in np.linspace(0, 1.5 - p, 61):
        A = amp([(0, p), (p + h, 1.5)], 801)/A1
        if A > best[0]:
            best = (A, (round(p, 3), round(h, 3)))
print('brute-force max over single blocked strip:', best)

# 登録した答えとの照合（素元波を1つずつ足した複素数の和の大きさ。弦・円弧の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, minimize_scalar
_gx,_gw=np.polynomial.legendre.leggauss(40)
def _Z(iv,L,th,R=None):                        # 開口部 iv の素元波の和（単位幅あたり振幅1）。R を与えると、距離 R の点 P までの本当の距離で計算する
    z=0j
    for lo_,hi_ in iv:
        x_=(lo_+hi_)/2+(hi_-lo_)/2*_gx
        path=-x_*np.sin(th) if R is None else np.hypot(R*np.cos(th),R*np.sin(th)-x_)-R
        z+=np.sum(_gw*np.exp(-2j*np.pi*path/L))*(hi_-lo_)/2
    return z
_amp=lambda iv,L,th:abs(_Z(iv,L,th))
def _first0(L,th):                             # w を 0 から増やし、振幅が初めて 0 になる所（走査してから極小を詰める）
    w_=np.linspace(0,8*L,8001)[1:]; a_=np.array([_amp([(0,v)],L,th) for v in w_])
    i=next(i for i in range(1,len(a_)-1) if a_[i]<a_[i-1] and a_[i]<=a_[i+1] and a_[i]<.02*a_.max())
    r=minimize_scalar(lambda v:_amp([(0,v)],L,th),bounds=(w_[i-1],w_[i+1]),method='bounded',options=dict(xatol=1e-13)); assert r.fun<1e-7*L; return r.x
_LT=[(1.37,.62),(.83,1.13)]; _w0=[_first0(*q) for q in _LT]                      # (λ, θ) の組と、そのときの w_0
_sets=[dict(A_1=2.3,w_0=_w0[0],w=.37*_w0[0],h=.29*_w0[0],p=.23*_w0[0],L=_LT[0][0],th=_LT[0][1]),
       dict(A_1=.71,w_0=_w0[1],w=1.83*_w0[1],h=.81*_w0[1],p=.68*_w0[1],L=_LT[1][0],th=_LT[1][1])]   # 2組目は w>w_0
_r=lambda s,iv:_amp(iv,s['L'],s['th'])/_amp([(0,s['w_0']/2)],s['L'],s['th'])     # A_1 を単位にした振幅
_b3=lambda s,p_,h_:_r(s,[(0,p_),(p_+h_,s['w_0'])])
_b4=lambda s,p_,h_:_r(s,[(0,p_),(p_+h_,1.5*s['w_0'])])
def _pm(s):                                    # (4) p を 0≦p≦w_0 の端まで走査し、最大の p と最大値
    W=s['w_0']; g_=np.linspace(0,W,401); a_=np.array([_b4(s,q,W/2) for q in g_]); assert np.sum(a_>a_.max()-1e-9)==1; q=g_[a_.argmax()]
    q=brentq(lambda v:_b4(s,v+1e-3*W,W/2)-_b4(s,v-1e-3*W,W/2),q-.01*W,q+.01*W,xtol=1e-14); return q,_b4(s,q,W/2)
check(__file__, [('2','A(w)/A_1',lambda s:_r(s,[(0,s['w'])])),('3','振幅',lambda s:s['A_1']*_b3(s,s['p']*.2,s['h'])),
                 ('4','ふさがないときの振幅',lambda s:s['A_1']*_r(s,[(0,1.5*s['w_0'])])),('4','ふさいだときの振幅',lambda s:s['A_1']*_b4(s,s['p'],s['w_0']/2)),
                 ('4','最大になる p',lambda s:_pm(s)[0]),('4','最大値',lambda s:s['A_1']*_pm(s)[1])], vals=_sets)
_tex=[]; _best=[]
for (L_,th_),W,s in zip(_LT,_w0,_sets):
    _tex+=[('1 w',W,L_/np.sin(th_),1e-6),('2 直径 A_1 と円周 ℓ',_amp([(0,W/2)],L_,th_),W/np.pi,1e-6),('4 残りの2つの中心の差',(s['p']+W/2+1.5*W)/2-s['p']/2,W,1e-6)]
    v_=[_r(s,[(0,q*W)]) for q in np.linspace(.01,3,300)]; assert max(v_)<=1+1e-6 and abs(v_[49]-1)<1e-6             # (2) w_0/2 で最大（w>w_0 も含む）
    for h_ in (.1,.45,.8): v_=[_b3(s,q*(1-h_)*W,h_*W) for q in np.linspace(0,1,21)]; assert max(v_)-min(v_)<1e-6      # (3) ふさぐ位置によらない
    for p_ in np.linspace(.05,.95,19)*W:                                          # (4) 残りの2つの部分は同位相で同じ大きさ
        q=_Z([(0,p_)],L_,th_)/_Z([(p_+W/2,1.5*W)],L_,th_); assert abs(q-1)<1e-6
    _g=[(_b4(s,p_*W,h_*W),p_,h_) for p_ in np.linspace(0,1.5,61) for h_ in np.linspace(0,1.5,61) if p_+h_<=1.5+1e-9]; _best.append(max(_g))
    assert _best[-1][0]<=2+1e-6 and np.allclose(_best[-1][1:],.5)                 # (5) 位置と幅の総当たりで 2A_1 を超えない。等号は p=h=w_0/2
    for iv in ([(0,s['w'])],[(0,.5*W),(W,1.5*W)]): assert abs(abs(_Z(iv,L_,th_,1e7*L_))-_amp(iv,L_,th_))<1e-5   # 本当の距離でも同じ
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)
print('w_0 =',_w0,' (4) の p/w_0・最大/A_1 =',[(_pm(s)[0]/s['w_0'],_pm(s)[1]) for s in _sets],' (5) 総当たりの最大（値, p/w_0, h/w_0）=',_best)
print('PHY-WAV-010：記述の式',len(_tex),'個と一致')

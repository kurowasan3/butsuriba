# P48-1 verification: source moving toward wall, reverses at x=b; observer at x=0, wall at x=L
import numpy as np, sympy as sp
from scipy.optimize import brentq
f,c,v=sp.symbols('f c v',positive=True)
fd=f*c/(c+v); fr=f*c/(c-v)
B=sp.simplify(fr-fd); print('beat before',B)  # 2cfv/(c^2-v^2)
B2=sp.simplify(f*c/(c-v)-f*c/(c+v)); print('beat after',B2, sp.simplify(B-B2))
Bstop=sp.simplify(fr-f); print('stop case beat', Bstop)
# numeric retarded-time simulation
fv,cv,vv,b,L=680.0,340.0,1.0,34.0,119.0
tr=b/vv
def X(t): return vv*t if t<=tr else b-vv*(t-tr)
def phase_direct(t):   # emission time te: t = te + X(te)/c
    te=brentq(lambda s: s+X(s)/cv-t,0,t); return 2*np.pi*fv*te
def phase_refl(t):     # path X->wall->0 : (L-X)+L
    te=brentq(lambda s: s+(2*L-X(s))/cv-t,0,t); return 2*np.pi*fv*te
def freq(ph,t,h=1e-3): return (ph(t+h)-ph(t-h))/(2*h)/(2*np.pi)
for t in [20,34.05,34.2,34.4,34.55,34.7,40]:
    fd_,fr_=freq(phase_direct,t),freq(phase_refl,t)
    print(t, round(fd_,4), round(fr_,4), 'beat',round(abs(fr_-fd_),4))
T1=b/vv+b/cv; T2=b/vv+(2*L-b)/cv; print('T1,T2',T1,T2,'tau',T2-T1)
# inverse
Bm,T1m,T2m=4.0,34.1,34.6
vs=sp.symbols('vs',positive=True)
vsol=sp.nsolve(2*fv*cv*vs/(cv**2-vs**2)-Bm,vs,1); print('v',vsol)
bsol=vsol*cv*T1m/(cv+vsol); Lsol=(cv*T2m-bsol*(cv-vsol)/vsol)/2; print('b',bsol,'L',Lsol)
# L-b from tau
print('L-b', cv*(T2m-T1m)/2)

# 登録した答えとの照合（採点欄が無いので、答えの式・数値を表にして比べる）。音が出た時刻と O に届く時刻を対応させ、うなりを時刻の走査で調べる
from scipy.optimize import fsolve
def _sim(f_,c_,v_,b_,L_,mode):                 # 時刻 t に O で聞こえるうなりの振動数（片方しか届いていなければ 0）
    tq=b_/v_; te=np.array([0,tq,2*tq])         # S の運動が変わる時刻。間は等速なので、届く時刻は te の1次式
    x=np.array([0,b_,0. if mode=='turn' else b_])
    ad,ar=te+x/c_, te+(L_-x)/c_+L_/c_          # 直接音・反射音が届く時刻
    n=lambda t,a: f_*np.interp(t,a,te)         # 時刻 t までに届いた波の数
    h=1e-6*tq
    return lambda t: 0. if t<ar[0] else abs((n(t+h,ar)-n(t,ar))-(n(t+h,ad)-n(t,ad)))/h
def _jumps(B,t0,t1,m=4001):                    # うなりの振動数が変わる時刻を走査と二分法で全部さがす
    g=np.linspace(t0,t1,m); y=np.array([B(t) for t in g]); out=[]
    for i in np.where(abs(np.diff(y))>1e-6)[0]:
        lo,hi=g[i],g[i+1]
        for _ in range(45): mid=(lo+hi)/2; lo,hi=(mid,hi) if abs(B(mid)-y[i])<1e-6 else (lo,mid)
        if not out or lo-out[-1]>1e-4*t1: out.append(lo)
    return out
_tex=[]
for _f,_c,_v,_b,_L in [(3.7,2.9,.31,1.9,2.3),(5.1,1.7,.43,1.1,1.6)]:     # どちらも 2L/c<b/v
    _end=1.99*_b/_v; _fb=2*_f*_c*_v/(_c**2-_v**2)
    for _mode in ('turn','stop'):
        _B=_sim(_f,_c,_v,_b,_L,_mode); _J=_jumps(_B,0,_end); assert len(_J)==3        # 反射音が届き始める時刻、t1、t2
        _m=[_B((p+q)/2) for p,q in zip(_J,_J[1:]+[_end])]                             # 各時間帯のうなり
        assert _B(_J[0]/2)==0 and abs(_J[0]-2*_L/_c)<1e-4*_J[0]                       # 2L/c より前は反射音が無く、うなりも無い
        _tex+=[(_mode+' はじめ',_m[0],_fb,1e-6),(_mode+' t1',_J[1],_b/_v+_b/_c,1e-5),(_mode+' t2',_J[2],_b/_v+(2*_L-_b)/_c,1e-5)]
        if _mode=='turn': assert _m[1]<1e-6; _tex+=[('2 τ',_J[2]-_J[1],2*(_L-_b)/_c,1e-4),('2 ふたたび',_m[2],2*_f*_c*_v/(_c**2-_v**2),1e-6)]
        else: assert _m[2]<1e-6; _tex+=[('3 途中',_m[1],_f*_v/(_c-_v),1e-6)]
# (4) はじめのうなり 4.0 Hz、t1、t2 から v、b、L を解き直す（v≪c の近似は使わない）
def _eq(z):
    v_,b_,L_=z; r=np.array([0,1e-3]); d=r+v_*r/340; w=r+(2*L_-v_*r)/340              # 続いて出た2点が届く時刻
    return [680*1e-3*(1/np.diff(w)[0]-1/np.diff(d)[0])-4.0, b_/v_+b_/340-34.10, b_/v_+(2*L_-b_)/340-34.60]
_z=fsolve(_eq,[2.,50.,100.],xtol=1e-13); _r2=lambda x: float(f'{x:.1e}')            # 有効数字2桁に丸める
_tex+=[('4 v',_r2(_z[0]),1.0,1e-9),('4 b',_r2(_z[1]),34.,1e-9),('4 L',_r2(_z[2]),1.2e2,1e-9)]
assert 2*_z[2]/340<_z[1]/_z[0]                 # 問題文の前提（Q に着く前に反射音が届いている）
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)                    # 名前、計算、答え、ずれの範囲
print('PHY-SND-007：答えの式・数値',len(_tex),'個と一致。丸める前 v,b,L =',_z)

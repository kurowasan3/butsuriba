# O20263-1 verification: exact ray tracing through a glass hemisphere (flat face toward light)
import sympy as sp, numpy as np
R,n,y=sp.symbols('R n y',positive=True)
th=sp.asin(y/R); ph=sp.asin(n*y/R)
CF=R*sp.sin(ph)/sp.sin(ph-th)
print('paraxial:',sp.limit(CF,y,0))
CFc=sp.limit(CF,y,R/n,'-'); print('at y->R/n:',sp.simplify(CFc))
v=CF.subs({n:sp.sqrt(3),y:R/2}); print('n=sqrt3,y=R/2:',sp.nsimplify(sp.simplify(v)))
print('paraxial n=sqrt3:',sp.radsimp(sp.limit(CF,y,0).subs(n,sp.sqrt(3))))
# numerical ray tracing independent: vector Snell
def trace(yv,nv,nout=1.0,Rv=1.0):
    xA=np.sqrt(Rv**2-yv**2); P=np.array([xA,yv]); nrm=P/Rv; d=np.array([1.0,0])
    mu=nv/nout; cosi=d@nrm; s2=mu**2*(1-cosi**2)
    if s2>1: return None
    t=mu*d+(np.sqrt(1-s2)-mu*cosi)*nrm
    s=-P[1]/t[1]; return P[0]+s*t[0], t
for yv in [1e-4,0.3,0.5,0.57]:
    print(yv, trace(yv,np.sqrt(3))[0], float(CF.subs({R:1,n:sp.sqrt(3),y:yv})))
print('TIR at 0.58:',trace(0.58,np.sqrt(3)))
# monotonic decrease check
ys=np.linspace(1e-4,1/np.sqrt(3)-1e-6,2000); xs=[trace(t,np.sqrt(3))[0] for t in ys]
print('monotone decreasing:',np.all(np.diff(xs)<0))
# blur at paraxial focus screen for y=R/2
xp=(3+np.sqrt(3))/2; x1,t=trace(0.5,np.sqrt(3)); yscreen=0+(xp-x1)*t[1]/t[0]
print('screen height',yscreen,' expected -(sqrt3-1)/2=',-(np.sqrt(3)-1)/2)
# liquid nA=1.2 (n=sqrt3): paraxial CF and yc
nA=sp.symbols('n_A',positive=True)
CFl=sp.limit(CF.subs(n,n/nA),y,0); print('liquid paraxial CF:',sp.simplify(CFl),' VF:',sp.simplify(CFl-R))
print('numeric liquid check',trace(1e-5,np.sqrt(3),1.2)[0], float((sp.sqrt(3)/(sp.sqrt(3)-1.2))))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# 値はどれも、ベクトルのスネルの法則による光線追跡 trace から出す（半径 1 で追跡して R 倍）
def _sins(s):                                              # 球面の法線と光線の外積＝sinθ、sinφ
    yv=s[y]/s[R]; N_=np.array([np.sqrt(1-yv**2),yv]); t_=trace(yv,s[n])[1]
    return N_[1]*1.0, N_[1]*t_[0]-N_[0]*t_[1]
def _yc(nv,no=1.0):                                        # 出られる高さの上限（二分法）と、そこでの CF
    lo,hi=0.,1.-1e-12
    for _ in range(80):
        mid=(lo+hi)/2
        lo,hi=(mid,hi) if trace(mid,nv,no) is not None else (lo,mid)
    return lo,trace(lo,nv,no)[0]
_near=lambda nv,no=1.0: trace(1e-5,nv,no)[0]                # 近軸光線の CF
_q3=np.sqrt(3); _x5,_t5=trace(.5,_q3); _scr=(_near(_q3)-_x5)*_t5[1]/_t5[0]      # F0 のスクリーン上の高さ（負：光線と反対側）
assert _scr<0
def _set(Rv,nv,yv,nav): return {R:Rv,n:nv,y:yv,nA:nav,'theta':np.arcsin(yv/Rv),'phi':np.arcsin(nv*yv/Rv)}
check(__file__, [('1','sin(θ)',lambda s:_sins(s)[0]), ('1','sin(φ)',lambda s:_sins(s)[1]),
      ('2','CF',lambda s:s[R]*trace(s[y]/s[R],s[n])[0]), ('2','CF_0',lambda s:s[R]*_near(s[n])), ('2','VF_0',lambda s:s[R]*(_near(s[n])-1)),
      ('3','y_c',lambda s:s[R]*_yc(s[n])[0]), ('3','CF の極限',lambda s:s[R]*_yc(s[n])[1]),
      ('4','CF',lambda s:s[R]*_x5), ('4','光軸との距離',lambda s:-s[R]*_scr),
      ('5','y_c',lambda s:s[R]*_yc(s[n],s[nA])[0]), ('5','V からの距離',lambda s:s[R]*(_near(s[n],s[nA])-1))],
      vals=[_set(1.37,1.52,.71,1.21), _set(.83,1.83,.29,1.37)])
assert np.all(np.diff(xs)<0) and abs(xs[-1]-_yc(_q3)[1])<5e-3                    # CF は y とともに減り、上限で極限の値に近づく
_cl=[(_yc(1.52,1.52-e_)[0],_near(1.52,1.52-e_)-1) for e_ in (.1,.01,.001,1e-4)]     # n_A→n：y_c→R、距離→∞
assert all(p_[0]<q_[0]<1 and p_[1]<q_[1] for p_,q_ in zip(_cl,_cl[1:])) and _cl[-1][0]>.9999 and _cl[-1][1]>1e4

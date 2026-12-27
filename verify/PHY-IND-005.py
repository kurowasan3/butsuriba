# N40-1: quarter-sector coil rotating; Q1 field into page (+), Q4 out of page, x<0 none
import numpy as np, sympy as sp
B,l,w,R=1.3,0.7,2.0,0.9
T=2*np.pi/w
def overlap(lo,hi,a,b):
    return max(0.0,min(hi,b)-max(lo,a))
def Phi(t):
    phi=-np.pi+w*t           # sector spans [phi, phi+pi/2], OP = leading edge
    # bring to compare with quadrants: check several 2pi shifts
    tot=0
    for s in (-2*np.pi,0,2*np.pi):
        lo,hi=phi+s,phi+s+np.pi/2
        tot+=overlap(lo,hi,0,np.pi/2)-overlap(lo,hi,-np.pi/2,0)
    return B*l**2/2*tot
ts=np.linspace(0,T,40001); P=np.array([Phi(t) for t in ts])
dP=np.gradient(P,ts); I=-dP/R   # positive O->P (clockwise -> into page normal)
E0=B*l**2*w/2
for k in range(4):
    mid=(k+0.5)*T/4
    print('phase',k+1,'Phi(end)/(B l^2 pi/4)=',Phi((k+1)*T/4)/(B*l**2*np.pi/4),' I/(E0/R)=',np.interp(mid,ts,I)/(E0/R))
Qnum=np.trapezoid(I**2*R,ts); print('Q num',Qnum,' formula 3piB^2l^4w/(4R)=',3*np.pi*B**2*l**4*w/(4*R))
# external force at P: torque balance. each edge in field carries |I|, force |I|Bl at midpoint
f0=B**2*l**3*w/(4*R)
def nedges(t):
    phi=(-np.pi+w*t+np.pi)%(2*np.pi)-np.pi
    n=0
    for ang in (phi,phi+np.pi/2):
        a=(ang+np.pi)%(2*np.pi)-np.pi
        if -np.pi/2<a<np.pi/2: n+=1
    return n
for k in range(4):
    mid=(k+0.5)*T/4; Ii=abs(np.interp(mid,ts,I)); n=nedges(mid)
    f=n*Ii*B*l*(l/2)/l
    print('phase',k+1,'edges in field',n,' f/f0=',f/f0)
W=sum(n*f0*l*w*T/4 for n in [1,4,1,0]); print('work per rev',W)
# independent check via power balance f*l*w = I^2 R
for k in range(4):
    mid=(k+0.5)*T/4; Ii=np.interp(mid,ts,I)
    print('phase',k+1,'f(power)/f0=',Ii**2*R/(l*w)/f0)

# 登録した答えとの照合（記述だけの問題なので、答えの文中の式・数値と assert で比べる）
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
_q=T/4; _at=lambda k: (k+.5)*_q; _D=lambda F,t: (F(t+1e-4*T)-F(t-1e-4*T))/(2e-4*T)
_Pa=np.pi*B*l**2/4; _I0=B*l**2*w/(2*R); _f0=B**2*l**3*w/(4*R)
# (1) 直線的に変わる：区間の端と途中
for _k,(_s,_e) in enumerate([(0,-_Pa),(-_Pa,_Pa),(_Pa,0),(0,0)]):
    for _u in (0,.3,.8,1): assert _ok(Phi((_k+_u)*_q),_s+(_e-_s)*_u)
# (2)
_I=[-_D(Phi,_at(k))/R for k in range(4)]
assert all(_ok(i,j) for i,j in zip(_I,[_I0,-2*_I0,_I0,0]))
# (3) 第4象限も ⊗ 向きの場合は、x>0 にある部分の面積がそのまま磁束になる
def _Phi2(t): return B*l**2/2*sum(overlap(-np.pi+w*t+s,-np.pi/2+w*t+s,-np.pi/2,np.pi/2) for s in (-2*np.pi,0,2*np.pi))
_W=sum(i*i*R*_q for i in _I); _W2=sum((_D(_Phi2,_at(k))/R)**2*R*_q for k in range(4))
assert _ok(_W,3*np.pi*B**2*l**4*w/(4*R)) and _ok(_W/_W2,3)
assert _ok(Qnum,_W,2e-4)                                   # 折れ目で差分が鈍る分だけ、数値積分は粗い
# (4) 力のモーメントのつり合いと、仕事率のつり合い
for _k,_c in enumerate([1,4,1,0]):
    assert _ok(nedges(_at(_k))*abs(_I[_k])*B*l*(l/2)/l,_c*_f0) and _ok(_I[_k]**2*R/(l*w),_c*_f0)

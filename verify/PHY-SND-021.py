# S0305-1 verification: ring-tube acoustic interferometer with circulating air / rotating tube
import sympy as sp, numpy as np
from scipy.optimize import brentq
f,l,V,u,u1,u2=sp.symbols('f ell V u u1 u2',positive=True)
lam_cw=(V+u)/f; lam_ccw=(V-u)/f
dphi=sp.simplify(2*sp.pi*(l/lam_ccw-l/lam_cw)); print('dphi =',sp.factor(dphi))
dphi_t=sp.simplify(2*sp.pi*f*(l/(V-u)-l/(V+u))); print('time method equal:',sp.simplify(dphi-dphi_t)==0)
# first silence
us=sp.solve(sp.Eq(dphi,sp.pi),u); print('u_first =',us)
# inverse
Vs,F=sp.symbols('Vs F',positive=True)
sol=sp.solve([sp.Eq(4*F*u1,Vs**2-u1**2),sp.Eq(4*F*u2,3*(Vs**2-u2**2))],[Vs,F],dict=True)
print('inverse:',[ {k:sp.factor(v) for k,v in s.items()} for s in sol])
# numeric round trip
fn,ln,Vn=500.0,2.0,340.0
g=lambda uu,k: 4*fn*ln*uu/(Vn**2-uu**2)-(2*k+1)
U1=brentq(lambda x:g(x,0),1e-9,Vn-1e-6); U2=brentq(lambda x:g(x,1),1e-9,Vn-1e-6)
Vrec=np.sqrt(U1*U2*(3*U2-U1)/(3*U1-U2)); print('U1,U2',U1,U2,' V recovered',Vrec,' f*l recovered',(Vrec**2-U1**2)/(4*U1))
# (3) lab frame: air at rest, tube (source P, mic Q) rotates; rim speed un.
# arc coordinate s along ring (circumference 2l) in lab; P at s=un*t, Q at s=l+un*t.
un=30.0; t_obs=1.0
# CW-going sound (direction +s): emitted at te from P(te), arrives Q at t_obs: V*(t_obs-te) = (l+un*t_obs) - un*te  (mod 2l, take first)
te_cw=brentq(lambda te: Vn*(t_obs-te)-((ln+un*t_obs)-un*te),t_obs-1,t_obs)
# CCW (-s): V*(t_obs-te) = un*te + 2l - (l+un*t_obs)... distance going backwards from P(te) to Q(t_obs): P - Q + 2l
te_ccw=brentq(lambda te: Vn*(t_obs-te)-((un*te)-(ln+un*t_obs)+2*ln),t_obs-1,t_obs)
dphi_lab=2*np.pi*fn*(te_ccw-te_cw)  # source phase 2 pi f te (source clock = lab clock, Galilean)
print('lab-frame dphi',dphi_lab,' tube-frame formula',4*np.pi*fn*ln*un/(Vn**2-un**2))
# received frequency: d(te)/dt_obs for each path should be 1
h=1e-3
te_cw2=brentq(lambda te: Vn*(t_obs+h-te)-((ln+un*(t_obs+h))-un*te),t_obs+h-1,t_obs+h)
print('received freq factor CW',(te_cw2-te_cw)/h)

# 登録した答えとの照合（地面から見て、山が P を出た時刻と Q に届く時刻を1つずつ追う）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import fsolve
def _go(te,s,l,V,ua,ut):                        # s=+1 時計回り（上の半周）、−1 反時計回り（下）。空気は ua、管は ut で時計回りに動く。Q に届く時刻
    gap=lambda t: l+s*ut*t-s*ut*te-(V+s*ua)*(t-te)      # 音の先に残る Q までの道のり（時刻 te に P から Q まではどちら回りも l）
    return brentq(gap,te,te+1e5*l/V,xtol=1e-15,rtol=1e-15)
def _ph(f,l,V,ua,ut):                           # 同じ時刻に Q に届く2つの音の位相の差（上−下）
    t=_go(0.,1,l,V,ua,ut); te=brentq(lambda z:_go(z,-1,l,V,ua,ut)-t,-1e4*l/V,1e4*l/V,xtol=1e-14,rtol=1e-15)
    return 2*np.pi*f*(0.-te)
def _lam(s,q):                                  # 管に対する波長：同じ時刻の、続く2つの山の位置の差
    c=lambda te,t:(q['V']+s*q['u'])*(t-te)
    return c(0,9/q['f'])-c(1/q['f'],9/q['f'])
def _inv(q):                                    # (2) 位相差が π、3π になる V と fℓ を逆算（ℓ=1 とおくと fℓ=f）
    a,b=q['u_1'],q['u_2']; F=lambda z:[abs(_ph(z[1],1.,b+abs(z[0]),k,0.))/np.pi-m for k,m in ((a,1),(b,3))]
    z=fsolve(F,[.5*b,b],xtol=1e-13); assert max(map(abs,F(z)))<1e-9
    return b+abs(z[0]),z[1]
_fQ=lambda s,q: 1/(_go(1/q['f'],s,q['l'],q['V'],0.,q['u'])-_go(0.,s,q['l'],q['V'],0.,q['u']))   # (3) 続く2つの山が届く間隔から
_sets=[dict(f=1.37,l=2.3,V=2.9,u=.61,u_1=.53,u_2=1.21),dict(f=.71,l=1.9,V=1.7,u=.97,u_1=.37,u_2=1.03)]
check(__file__, [('1','上の半周の波長',lambda q:_lam(1,q)),('1','下の半周の波長',lambda q:_lam(-1,q)),('1','Δφ',lambda q:_ph(q['f'],q['l'],q['V'],q['u'],0.)),
                 ('2','V',lambda q:_inv(q)[0]),('2','f l',lambda q:_inv(q)[1]),
                 ('3','上の半周の時間',lambda q:_go(0.,1,q['l'],q['V'],0.,q['u'])),('3','下の半周の時間',lambda q:_go(0.,-1,q['l'],q['V'],0.,q['u'])),
                 ('3','受け取る振動数',lambda q:_fQ(1,q)),('4','位相差',lambda q:_ph(q['f'],q['l'],q['V'],q['u'],q['u']))], vals=_sets)
_tab=[]
for _q in _sets:
    f_,l_,V_,u_=[_q[k] for k in 'flVu']; _p3=_ph(f_,l_,V_,0.,u_); assert _p3<0<_ph(f_,l_,V_,u_,0.)      # (3) では上の半周の音が遅れる
    assert abs(_fQ(-1,_q)/f_-1)<1e-9
    _tab+=[('3 |Δφ|',abs(_p3),4*np.pi*f_*l_*u_/(V_**2-u_**2),1e-8)]
    # (2) 逆算した V、fℓ で u を 0 から V まで走査し、和の強さの極小（消音）の1・2回目が u1、u2 になるか
    Vv,F_=_inv(_q); us=np.linspace(0,.999*Vv,4001); ph=np.array([_ph(F_,1.,Vv,k,0.) for k in us]); I=np.abs(1+np.exp(1j*ph))
    m=[k for k in range(1,4000) if I[k]<=I[k-1] and I[k]<I[k+1]][:2]; h=us[1]
    assert abs(us[m[0]]-_q['u_1'])<=h and abs(us[m[1]]-_q['u_2'])<=h and _q['u_2']<3*_q['u_1']
    assert abs(ph[0])<1e-9 and np.all(np.diff(ph)>0) and np.all(np.diff(ph[:3000],2)>0)              # 原点を通り、増加で下に凸
for _s in (.05,1.,20.):                         # 音速・fℓ を先に決めても u2<3u1（u1、u2 は二分法で探す）
    _a,_b=[brentq(lambda k:_ph(_s,1.,1.,k,0.)-m*np.pi,1e-9,1-1e-4) for m in (1,3)]; assert _a<_b<3*_a
for _k,_p,_a,_t in _tab: assert abs(_p-_a)<=_t*abs(_a), (_k,_p,_a)
print('PHY-SND-021：記述の式',len(_tab),'個と一致')

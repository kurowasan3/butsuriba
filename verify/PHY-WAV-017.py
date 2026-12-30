# S0304-1 verification: reflection/transmission at mass-chain junction, inverse problem, finite slab
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
A,B,C,mu=sp.symbols('A B C mu',real=True)
sols=sp.solve([sp.Eq(A+B,C),sp.Eq(A**2,B**2+mu*C**2)],[B,C],dict=True)
print('solutions:',sols)
# also via slope continuity (force continuity, same G,d): k1(A-B)=k2 C, k2=mu k1
s2=sp.solve([sp.Eq(A+B,C),sp.Eq(A-B,mu*C)],[B,C]); print('slope method:',s2)
Bf=lambda m:(1-m)/(1+m); Cf=lambda m:2/(1+m)
# inverse: B=-A/2 -> mu
print('mu from B=-1/2:',sp.solve(sp.Eq((1-mu)/(1+mu),-sp.Rational(1,2)),mu))
m_=3; r_in=Bf(1/sp.Integer(m_)); t_out=Cf(1/sp.Integer(m_))
print('heavy->light r,t =',r_in,t_out)
t1=Cf(sp.Integer(m_))*t_out; print('first transmitted',t1,' ratio',r_in**2)
ET=sp.summation((t1*r_in**(2*sp.Symbol('k')))**2,(sp.Symbol('k'),0,sp.oo))
R1=Bf(sp.Integer(m_))**2
R2=sp.summation((Cf(sp.Integer(m_))*r_in*t_out*r_in**(2*sp.Symbol('k')))**2,(sp.Symbol('k'),0,sp.oo))
print('E transmitted',ET,' reflected',R1+R2,' sum',ET+R1+R2)
# --- numerical chain: masses m (x<0), 9m in slab of length ell, then m ---
G=1.0; m=1.0; d=1.0; Mh=9.0
NL=4600; NS=150; NR=4600  # slab ell = 150 d
masses=np.concatenate((np.full(NL,m),np.full(NS,Mh),np.full(NR,m)))
n=len(masses); v=d*np.sqrt(G/m); V=d*np.sqrt(G/Mh)
sig=20.0; x0=-200.0
xi=(np.arange(n)-NL)*d  # equilibrium positions, slab 0..(NS-1)d
z0=np.exp(-((xi-x0)/sig)**2/2); vz0=-v*np.gradient(z0,d)  # right-moving pulse: z=f(x-vt) -> dz/dt=-v f'
def rhs(t,y):
    z=y[:n]; w=y[n:]
    ze=np.concatenate(([z[0]],z,[z[-1]]))  # free ends (far away)
    f=G*(ze[2:]-2*ze[1:-1]+ze[:-2]); return np.concatenate((w,f/masses))
Tend=4300.0
sol=solve_ivp(rhs,(0,Tend),np.concatenate((z0,vz0)),t_eval=[400.0,Tend],method='RK45',rtol=1e-8,atol=1e-11,max_step=0.5)
def energy(y,sl):
    z=y[:n]; w=y[n:]; ke=0.5*np.sum(masses[sl]*w[sl]**2)
    dz=np.diff(z); pe=0.5*G*np.sum(dz[sl.start:sl.stop-1]**2) if sl.stop is not None else 0.5*G*np.sum(dz[sl.start:]**2)
    return ke+pe
E0=energy(np.concatenate((z0,vz0)),slice(0,NL))
y=sol.y[:,-1]
EL=energy(y,slice(0,NL)); ES=energy(y,slice(NL,NL+NS)); ER=energy(y,slice(NL+NS,n))
print('energy fractions at t=Tend: left',EL/E0,' slab',ES/E0,' right',ER/E0)
# amplitude of first reflected and first transmitted pulse
zt=y[:n]
left=zt[:NL]; pkl=[(round(xi[i]),round(left[i],4)) for i in range(1,NL-1) if abs(left[i])>0.005 and abs(left[i])>=abs(left[i-1]) and abs(left[i])>=abs(left[i+1])]
print('left-region extrema (pos, amp): expected -0.5, +0.375, +0.094, +0.023:',pkl)
right=zt[NL+NS:]; 
# list local peaks in right region above 0.01
pk=[(i,right[i]) for i in range(1,len(right)-1) if right[i]>right[i-1] and right[i]>=right[i+1] and right[i]>0.01]
print('right-region peaks (pos, amp):',[(round(xi[NL+NS+i]),round(a,4)) for i,a in pk])
print('expected 0.75, 0.1875, 0.0469, 0.0117 separated by 6*ell = 900 d')
y1=sol.y[:,0]; zl=y1[:NL]; print('t=400 reflected min',zl.min())

# 登録した答えとの照合（つなぎ目の小球の運動方程式を、波長が d より十分長い正弦波で解き、パルスを1つずつ追う。答えの式と連続体の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_kd=lambda M_,w: 2*np.arcsin(w*np.sqrt(M_)/2)   # G=d=1 の列の運動方程式 -Mω²z=G(z₊+z₋-2z) をみたす波数
_spd=lambda M_,w=1e-6: w/_kd(M_,w)              # 波の速さ
def _jn(m1,m2,w=1e-7):                          # 質量 m1 の列から m2 の列へ入る波（振幅1）の (反射, 透過)。境目の小球は m2
    p,q=_kd(m1,w),_kd(m2,w)                     # e^{iωt} の振幅で書く：B+1=C と、境目の小球の運動方程式
    r_,t_=np.linalg.solve([[-1,1],[np.expm1(-1j*p),np.expm1(-1j*q)+m2*w*w]],[1,-np.expm1(1j*p)])
    assert abs(r_.imag)<1e-5 and abs(t_.imag)<1e-5; return r_.real,t_.real
_M=brentq(lambda M_:_jn(1.,M_)[0]+.5,1.01,50,xtol=1e-10)                        # 反射が谷形で深さ 1/2 になる質量（m=1）
_scan=[M_ for M_ in np.arange(.05,40,.05) if abs(_jn(1.,M_)[0]+.5)<.003]; assert all(abs(M_-_M)<.2 for M_ in _scan) and _scan   # ほかに解は無い
def _track(n_):                                 # 高さ1のパルスを追う：右へ出た (時刻, 高さ)、左へ出た (時刻, 高さ)、II の中の高さ。長さ ℓ=1・媒質 I の速さ 1
    (r1,t1_),(r2,t2_)=_jn(1.,_M),_jn(_M,1.); dt=_spd(1.)/_spd(_M); R_,L_,I_=[],[(0.,r1)],[t1_]; t_,h_=0.,t1_
    for j in range(n_):
        t_+=dt; (R_ if j%2==0 else L_).append((t_,h_*t2_)); h_*=r2; I_.append(h_)
    return R_,L_,I_
_R,_L,_I=_track(60); _ER,_EL=sum(h*h for _,h in _R),sum(h*h for _,h in _L)       # 媒質 I どうしなので高さの2乗の比がエネルギーの比
_sets=[dict(A=1.3,mu=1.9,m=.7,A_0=2.3,l=3.1,v=1.7),dict(A=.8,mu=.43,m=2.6,A_0=.67,l=5.9,v=.53)]
check(__file__, [('1','B',lambda s:s['A']*_jn(1.,s['mu']**2)[0]),('1','C',lambda s:s['A']*_jn(1.,s['mu']**2)[1]),('2','M',lambda s:s['m']*_M),
                 ('3','1番目のパルスの高さ',lambda s:s['A_0']*_R[0][1]),('3','2番目以降は直前の何倍か',_R[1][1]/_R[0][1]),
                 ('3','時間間隔',lambda s:(_R[1][0]-_R[0][0])*s['l']/s['v']),('4','x>l の側の割合',_ER),('4','x<0 の側の割合',_EL)], vals=_sets)
assert all(h>0 for _,h in _R) and _L[0][1]<0 and all(h>0 for _,h in _L[1:]) and _I[-1]<1e-15                 # 右へ出るのはすべて山形。左は最初だけ谷形。II には残らない
assert np.allclose([b[1]/a[1] for a,b in zip(_R,_R[1:])],_R[1][1]/_R[0][1]) and np.allclose(np.diff([a[0] for a in _R]),_R[1][0]-_R[0][0])
def _pw(M_,z_,w=1e-4): ph=np.linspace(0,2*np.pi,4001)[:-1]; x_=lambda j:z_*np.sin(ph-j*_kd(M_,w)); return np.mean((x_(0)-x_(1))*w*z_*np.cos(ph-_kd(M_,w)))  # ばねが右の小球にする仕事率の平均
for M_ in (1.,9.,2.3): assert abs(_pw(M_,1.4)/(1e-8/2*M_*_spd(M_)*1.4**2)-1)<1e-5                          # 問題文のエネルギーの式
for m_2 in (3.6,.2): r_,t_=_jn(1.,m_2); assert abs(_pw(1.,1.)-_pw(1.,r_)-_pw(m_2,t_))<1e-5*_pw(1.,1.)     # エネルギーの保存。反射の符号は重い側で負、軽い側で正
assert _jn(1.,3.6)[0]<0<_jn(1.,.2)[0]
_tex=[('3 I→II の反射',-_jn(1.,_M)[0],1/2),('3 I→II の透過',_jn(1.,_M)[1],1/2),('3 II→I の反射',_jn(_M,1.)[0],1/2),('3 II→I の透過',_jn(_M,1.)[1],3/2),('3 V/v',_spd(_M)/_spd(1.),1/3),
      ('4 左へ出る2番目',_L[1][1],3/8),('4 左の1番目のエネルギー',_L[0][1]**2,1/4),('4 左の2番目以降のエネルギー',_EL-_L[0][1]**2,3/20),('4 右の1番目のエネルギー',_R[0][1]**2,9/16),('4 等比級数の和',_ER/_R[0][1]**2,16/15),
      ('4 最初の境界で II へ入るエネルギー',_pw(_M,_jn(1.,_M)[1])/_pw(1.,1.),3/4),('図 II の中の2番目',_I[1],1/4),('図 II の中の3番目',_I[2],1/8),('図 右の2番目',_R[1][1],3/16)]
for _n,_p,_v in _tex: assert abs(_p-_v)<=1e-5*_v,(_n,_p,_v)
# 上の数値積分（幅のあるパルスなので、離散の列の分散で高さは往復のたびに 1 % ほどずつ余分に下がる）とも比べる
_pk=[(xi[NL+NS+i],h) for i,h in pk][::-1]; assert len(_pk)==4 and all(abs(h/a[1]-1)<.04 for (_,h),a in zip(_pk,_R))
assert all(abs((p_[0]-q_[0])/v/((_R[1][0]-_R[0][0])*NS*d/v)-1)<.005 for p_,q_ in zip(_pk,_pk[1:]))
assert abs(ER/E0-_ER)<.003 and abs(EL/E0-_EL)<.003 and ES/E0<1e-4 and all(abs(h/a[1]-1)<.05 for (_,h),a in zip(pkl,_L))
_y2=y1[NL:NL+NS]; _j=np.arange(NS); _w2=np.sqrt(np.sum(_y2*(_j-np.sum(_y2*_j)/np.sum(_y2))**2)/np.sum(_y2)); assert abs(_w2/sig-1/3)<.02                                # II に入ったパルスの幅は 1/3 に縮む（時間の幅は同じ）
print('丸める前：M/m =',_M,' 右へ',_ER,' 左へ',_EL,' 間隔/(ℓ/v) =',_R[1][0]-_R[0][0],' II の中の幅/I の幅 =',_w2/sig)
print('PHY-WAV-017：記述・図の数値',len(_tex),'個と一致')

# T20231-1: decay of a charged particle in uniform B: midpoint of daughters' gyration centres = parent's centre
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
q,B,m=1.0,1.0,1.0; R0=1.0
V0=q*B*R0/(2*m)   # X: mass 4m, charge 2q: R0=4m V0/(2qB)
def centre(r,p,e):  # positive charge, B along +z: c = r + p x z /(eB)
    return r+np.array([p[1],-p[0]])/(e*B)
def traj(r,v,mass,e,T):
    def f(t,y): return [y[2],y[3], e/mass*(y[3]*B), e/mass*(-y[2]*B)]
    return solve_ivp(f,[0,T],[*r,*v],rtol=1e-11,atol=1e-12,dense_output=True)
# parent check: start at P=(0,R0) moving +x -> clockwise about O
P=np.array([0.0,R0]); t_hat=np.array([1.0,0.0])
print('parent centre',centre(P,4*m*V0*t_hat,2*q))
rng=np.random.default_rng(1)
for trial in range(3):
    ang=rng.uniform(0,2*np.pi); u=rng.uniform(0.2,3)*V0
    e_=np.array([np.cos(ang),np.sin(ang)])
    vA=V0*t_hat+u*e_; vB=V0*t_hat-u/3*e_
    cA=centre(P,m*vA,q); cB=centre(P,3*m*vB,q)
    print('random emission: (cA+cB)/2 =',(cA+cB)/2)
# forward emission: radii & tangency & meeting time
for u in [0.5*V0,2*V0,4*V0]:
    vA=(V0+u)*t_hat; vB=(V0-u/3)*t_hat
    w=m*u/(q*B)
    cA=centre(P,m*vA,q); cB=centre(P,3*m*vB,q)
    print('u=',u,' rA',np.linalg.norm(P-cA),' formula',abs(R0/2+w),' rB',np.linalg.norm(P-cB),' formula',abs(1.5*R0-w))
    TA=2*np.pi*m/(q*B)
    sA=traj(P,vA,m,q,3.2*TA); sB=traj(P,vB,3*m,q,3.2*TA)
    ts=np.linspace(0.01,3.2*TA,200001)
    dist=np.linalg.norm(sA.sol(ts)[:2]-sB.sol(ts)[:2],axis=0)
    i=np.argmin(dist); print('   closest approach t/TA=',ts[i]/TA,' dist',dist[i],' pos',sA.sol(ts[i])[:2])
    # check no earlier near-meeting
    early=dist[(ts>0.1*TA)&(ts<2.9*TA)].min(); print('   min dist for 0.1TA<t<2.9TA:',early)
# B passes through O when w=R0 -> u=2V0, Q=(2/3) m u^2
u=2*V0; vB=(V0-u/3)*t_hat; cB=centre(P,3*m*vB,q); rB=np.linalg.norm(P-cB)
print('u=2V0: |cB|=',np.linalg.norm(cB),' rB=',rB, ' Q=',2/3*m*u**2,' (2/3)q^2B^2R0^2/m=',2/3*q**2*B**2*R0**2/m)
# energy release check: in X frame, A speed u, B speed u/3: KE = (1/2)m u^2+(1/2)3m(u/3)^2
uu,mm=sp.symbols('u m',positive=True); print('Q(u)=',sp.simplify(mm*uu**2/2+3*mm*(uu/3)**2/2))
# special case u=V0: both daughter circles coincide with X's circle -> A laps B at t=1.5 TA at the opposite point
u=V0; vA=(V0+u)*t_hat; vB=(V0-u/3)*t_hat; TA=2*np.pi*m/(q*B)
sA=traj(P,vA,m,q,3.2*TA); sB=traj(P,vB,3*m,q,3.2*TA)
ts=np.linspace(0.1*TA,3.2*TA,200001); dist=np.linalg.norm(sA.sol(ts)[:2]-sB.sol(ts)[:2],axis=0)
i=np.argmin(dist); print('u=V0: first meeting t/TA=',ts[np.argmax(dist<1e-3)]/TA,' at',sA.sol(ts[np.argmax(dist<1e-3)])[:2])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_q,_B,_m,_R0,_u,_w,_V=sp.symbols('q B m R_0 u w V',positive=True)
_rad=lambda mass,ch,vel: sp.simplify(mass*vel**2/(ch*sp.Matrix([vel,0,0]).cross(sp.Matrix([0,0,_B]))).norm())   # m v²/r=|q v×B|
_V0=sp.solve(sp.Eq(_rad(4*_m,2*_q,_V),_R0),_V)[0]
_uB=sp.solve(sp.Eq(_m*_u-3*_m*_V,0),_V)[0]                                   # X とともに動く観測者から見た B の速さ
_Q=_m*_u**2/2+3*_m*_uB**2/2
_vv=sp.symbols('vv',positive=True)
_rA,_rB=_rad(_m,_q,_vv).subs(_vv,_V0+_u),_rad(3*_m,_q,_vv).subs(_vv,_V0-_uB)
def _cen(r,vel,mass,ch,Bz):                                                  # 中心＝位置＋（力の向き）×半径
    F=ch*np.cross([*vel,0],[0,0,Bz])[:2]; return np.array(r)+F/np.linalg.norm(F)*mass*np.dot(vel,vel)/np.linalg.norm(F)
_vals=[{_q:1.3,_B:.7,_m:.45,_R0:1.6},{_q:.8,_B:2.1,_m:1.9,_R0:.57}]; _tex=[]; _Q5=[]
for _s,_k in zip(_vals,(.4,2.3)):
    _qn,_Bn,_mn,_Rn=[_s[c] for c in (_q,_B,_m,_R0)]; _v0=float(_V0.subs(_s)); _s[_u]=_k*_v0; _s[_w]=_mn*_s[_u]/(_qn*_Bn)
    _P=np.array([0,_Rn]); _T=2*np.pi*_mn/(_qn*_Bn)
    assert np.allclose(_cen(_P,[_v0,0],4*_mn,2*_qn,_Bn),0,atol=1e-12)          # 図の向き（P で右向き）で X の中心が O
    # (2) 任意の向きの運動量で、中心の向きと距離。軌道の数値積分とも比べる
    _a=rng.uniform(0,2*np.pi); _pv=1.7*np.array([np.cos(_a),np.sin(_a)]); _c=_cen([0,0],_pv/_mn,_mn,_qn,_Bn)
    _ang=np.degrees(np.angle((_c[0]+1j*_c[1])/(_pv[0]+1j*_pv[1])))
    _o=solve_ivp(lambda t,y:[y[2],y[3],*(_qn*np.cross([y[2],y[3],0],[0,0,_Bn])[:2]/_mn)],[0,_T],[0,0,*(_pv/_mn)],rtol=1e-10,atol=1e-12,t_eval=np.linspace(0,_T,65)[:-1])
    assert np.allclose(_o.y[:2].mean(1),_c,atol=1e-7)
    _tex+=[('(2) 時計回りに90°',-_ang,90), ('(2) 距離',np.linalg.norm(_c),1.7/(_qn*_Bn))]
    for _ in range(50):                                                        # 中点は放出の向き・Q によらず O
        _a,_uu=rng.uniform(0,2*np.pi),rng.uniform(.05,6)*_v0; _d=np.array([np.cos(_a),np.sin(_a)])
        _cA,_cB=_cen(_P,np.array([_v0,0])+_uu*_d,_mn,_qn,_Bn),_cen(_P,np.array([_v0,0])-_uu/3*_d,3*_mn,_qn,_Bn)
        assert np.allclose((_cA+_cB)/2,0,atol=1e-9)
    # (4) 0<u<3V0（u≠V0）を走査し、最初に出会う時刻と場所を探す
    def _pos(uu,t,X):
        vx,ms=((_v0+uu),_mn) if X=='A' else ((_v0-uu/3),3*_mn); c=_cen(_P,[vx,0],ms,_qn,_Bn); z=(_P-c)[0]+1j*(_P-c)[1]
        z=z*np.exp(-1j*_qn*_Bn/ms*t); return c[0]+z.real+1j*(c[1]+z.imag)
    _t=np.linspace(0,3.2*_T,32001)
    for _x in (.05,.3,.6,.9,.95,1.05,1.1,1.5,1.8,2,2.5,2.95):
        _D=abs(_pos(_x*_v0,_t,'A')-_pos(_x*_v0,_t,'B'))/_Rn; _late=_t>.05*_T; _near=_t[_late&(_D<1e-3)]
        assert len(_near) and abs(_near.mean()/_T-3)<.01, _x                    # 3T_A より前には近づかない
        _i=np.flatnonzero(_late)[np.argmin(_D[_late])]; assert _D[_i]<1e-9 and abs(_pos(_x*_v0,_t[_i],'A')-1j*_Rn)<1e-9*_Rn
        _tex.append(('(4) 再会の時刻',_t[_i],6*np.pi*_mn/(_qn*_Bn)))
    _D=abs(_pos(_v0,_t,'A')-_pos(_v0,_t,'B')); assert abs(_t[(_t>.05*_T)&(_D<1e-9)][0]/_T-1.5)<1e-3      # 除いた u=V0 では先に P の反対側で出会う
    # (5) B の円が O を通る u を全範囲で探す
    _h=lambda uu: np.linalg.norm(_cen(_P,[_v0-uu/3,0],3*_mn,_qn,_Bn))-3*_mn*(_v0-uu/3)/(_qn*_Bn)
    _g=np.linspace(.0011,2.9987,4001)*_v0; _y=np.array([_h(c) for c in _g]); _i=np.flatnonzero(_y[:-1]*_y[1:]<0); assert len(_i)==1
    _lo,_hi=_g[_i[0]],_g[_i[0]+1]
    for _ in range(60): _c=(_lo+_hi)/2; _lo,_hi=(_lo,_c) if _h(_c)*_h(_hi)>0 else (_c,_hi)
    _Q5.append(float(_Q.subs(_s|{_u:_hi})))
check(__file__, [('1','V_0',_V0), ('3','Q',_Q), ('3','r_A',_rA), ('3','r_B',_rB), ('5','Q',lambda s:_Q5[_vals.index(s)])], vals=_vals)
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*abs(_a), _n
print('PHY-MAG-014：記述欄の式 3 個と一致')

# P59-1 電場の圧力と気体のアナロジー
import sympy as sp
Q,e0,a,d,x,p0,V1,nR,T1,Vb=sp.symbols('Q epsilon0 a d x p0 V1 nR T1 V_b',positive=True)
U=Q**2*d/(2*e0*a*x)
F=-sp.diff(U,x); print('(1) F=',F,' per area/(e0E^2/2):',sp.simplify(F/(a*d)/(e0*(Q/(e0*a*x))**2/2)))
pE=F/(a*d); Vol=a*d*x
print('(2) pE*V^2=',sp.simplify(pE*Vol**2),' U/(pE V)=',sp.simplify(U/(pE*Vol)))
# (3) 状態1: pE1 = p0/2, gas p = p0/2, V=V1 ; 加熱して 2V1
Vv=sp.symbols('Vv',positive=True)
pEv=p0/2*(V1/Vv)**2
pg=p0-pEv
nRT1=p0/2*V1
T2=pg.subs(Vv,2*V1)*2*V1/nR
print('(3) T2/T1=',sp.simplify(T2/(nRT1/nR)))
dU=sp.Rational(3,2)*(pg.subs(Vv,2*V1)*2*V1-nRT1)
Wg=sp.integrate(pg,(Vv,V1,2*V1))
print('   dU=',sp.simplify(dU),' Wg=',sp.simplify(Wg),' Qheat=',sp.simplify(dU+Wg))
UE1=pEv.subs(Vv,V1)*V1; UE2=pEv.subs(Vv,2*V1)*2*V1
print('   field energy decrease',sp.simplify(UE1-UE2),' = ∫pE dV',sp.simplify(sp.integrate(pEv,(Vv,V1,2*V1))))
# 別解：全体のエネルギー収支 heat = dU_gas + p0 dV - (UE1-UE2)
print('   alt heat',sp.simplify(dU+p0*V1-(UE1-UE2)))
# (4) 電池接続：pE = p0/2 一定
Qh4=sp.Rational(5,2)*p0/2*V1
# 電池の仕事: 電荷 Q ∝ x（電圧一定）→ ΔQ = Q1, W = Q1 V = 2 UE1
Wbat=2*(p0/2*V1)
dUE4=p0/2*(2*V1)-p0/2*V1
WE=p0/2*V1
print('(4) heat',Qh4,' T2/T1=',sp.Rational(1,1)*(p0/2*2*V1)/(p0/2*V1),' Wbat',Wbat,' dUE',dUE4,' work by field pressure',WE,' check',sp.simplify(Wbat-dUE4-WE))
# 電圧一定での電場の圧力を V で： pE = e0 Vb^2/(2 d^2) は x によらない
C=e0*a*x/d; Ueff=-C*Vb**2/2
print('   pE (V const)=',sp.simplify(-sp.diff(Ueff,x)/(a*d)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
import numpy as np
from scipy.integrate import solve_ivp
_E=sp.symbols('E',positive=True)
_vals=[{Q:1.3,e0:.7,a:2.1,d:.45,x:1.6,p0:1.9,V1:.83,T1:2.7},{Q:.6,e0:1.8,a:.9,d:1.2,x:.75,p0:.52,V1:2.3,T1:1.4}]
for _s in _vals: _s[_E]=_s[Q]/(_s[e0]*_s[a]*_s[x])            # 極板間の電場の強さ
_Ff=lambda s: float(F.subs(s))
for _s in _vals:
    _U=lambda X: _s[Q]**2/(2*_s[e0]*_s[a]*X/_s[d])
    _h=1e-4*_s[x]; assert _ok((_U(_s[x]-_h)-_U(_s[x]+_h))/(2*_h),_Ff(_s)) and _U(_s[x]+_h)<_U(_s[x])   # (1) 外向き
    _P=lambda X: _s[Q]**2/(2*_s[e0]*_s[a]**2*X**2)
# (2) 電場：dU=−p dV を保つ γ と、内部エネルギー pV/(γ−1) から出る γ の両方
_g1=sp.simplify(-sp.diff(sp.log(pE),x)/sp.diff(sp.log(Vol),x)); _g2=sp.simplify(1+pE*Vol/U)
assert _g1==_g2
# (3)(4) つり合い p+pE=p0 を保って加熱：dQ=(3/2)d(pV)+p dV を体積で積分。初めの極板は pE=p0/2 になる電荷・電圧から
def _heat(s,mode,n=1):
    P0,v1,t1=s[p0],s[V1],s[T1]; ad,ee,dd=s[a]*s[d],s[e0],s[d]
    x1=v1/ad; c=lambda v: ee*s[a]*(v/ad)/dd
    v0=dd*np.sqrt(P0/ee); q0=c(v1)*v0                         # ε0 E²/2 = p0/2
    volt=lambda v: q0/c(v) if mode=='Q' else v0
    pe=lambda v: .5*ee*(volt(v)/dd)**2
    pg=lambda v: P0-pe(v)
    h=1e-5*v1; dp=lambda v:(pg(v+h)-pg(v-h))/(2*h); dq=lambda v:(c(v+h)-c(v-h))/(2*h)*v0 if mode=='V' else 0
    f=lambda v,y:[2.5*pg(v)+1.5*v*dp(v), v0*dq(v), pg(v), pe(v)]
    for v in np.linspace(v1,2*v1,50): assert f(v,0)[0]>0 and pg(v)/v+dp(v)>0      # いつも吸熱。等温でも W のつり合いは安定
    y=solve_ivp(f,[v1,2*v1],[0,0,0,0],rtol=1e-11,atol=1e-12).y[:,-1]
    ue=lambda v:.5*c(v)*volt(v)**2; T=lambda v:t1*pg(v)*v/(pg(v1)*v1)
    dU=1.5*(pg(2*v1)*2*v1-pg(v1)*v1)
    assert _ok(y[0],dU+y[2]) and _ok(y[1],ue(2*v1)-ue(v1)+y[3]) and _ok(y[0]+y[1],dU+ue(2*v1)-ue(v1)+P0*v1)   # 気体・電場・全体の収支
    return T(2*v1),y[0],y[1],volt(2*v1)*c(2*v1)/q0
_h3=[_heat(s,'Q') for s in _vals]; _h4=[_heat(s,'V') for s in _vals]
_pick=lambda L,j: (lambda s: L[[k for k,v in enumerate(_vals) if v is s or v==s][0]][j])
assert all(_ok(r[0],2*s[T1]) and _ok(r[3],2) for r,s in zip(_h4,_vals))
_tv=[('2 pE V^2',pE*Vol**2,Q**2*d**2/(2*e0)),('2 U=pE V',U,pE*Vol)]           # 記述欄の式（名前、計算、答え）
for _n,_c,_f in _tv:
    for _s in _vals: assert _ok(_c.subs(_s),_f.subs(_s)),_n
    if _n=='2 pE V^2': assert sp.simplify(sp.diff(_c,x))==0
check(__file__, [('1','力の大きさ',F),('1','p_E',F/(a*d)),('2','比熱比',_g1),('3','T_2',_pick(_h3,0)),('3','Q_in',_pick(_h3,1)),
                 ('4',"Q'_in",_pick(_h4,1)),('4','W_b',_pick(_h4,2))], vals=_vals)

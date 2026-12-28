# N66-1: endothermic threshold p+7Li->n+7Be, forward-cone neutrons
import sympy as sp, numpy as np
Qa=1.644  # |Q| MeV
K,q=sp.symbols('K q',positive=True)
# masses in units of nucleon mass: p=1, Li=7, n=1, Be=7
# CM speed^2 factor: KE of CM motion = K*1/8 ; available = 7/8 K
Kth=sp.solve(sp.Rational(7,8)*K-q,K)[0]; print('K_th=',Kth, float(Kth.subs(q,Qa)))
print('reverse (Li beam on H):',8*Qa)
# neutron KE at threshold: all move with V=v_p/8 -> K_n = K/64
print('K_n at threshold (MeV)',float(Kth.subs(q,Qa))/64)
# forward-only condition: w_n = V_cm
# 1/2 w^2 (units m=1) = (7/8)(7K/8 - q) ; 1/2 V^2 = K/64
Kup=sp.solve(sp.Eq(K/64,sp.Rational(7,8)*(sp.Rational(7,8)*K-q)),K)[0]; print('K_up=',Kup,float(Kup.subs(q,Qa)))
# spot check at K=1.90 (instance of the general formula in new (4))
Kv=1.90
V2=Kv/64*2; w2=2*sp.Rational(7,8)*(sp.Rational(7,8)*Kv-Qa)
V=np.sqrt(V2); w=np.sqrt(float(w2))
print('w/V',w/V,' alpha deg',np.degrees(np.arcsin(w/V)))
print('K_n at 0deg: ',0.5*(V+w)**2,0.5*(V-w)**2)
# direct brute-force check: momentum & energy conservation in lab, neutron at angle th
def kn(th):
    # unknowns: neutron speed vn along th; Be gets rest. masses 1 and 7. projectile p: m=1
    vp=np.sqrt(2*Kv)
    # Be momentum = (vp - vn cos, -vn sin); energy: Kv - Qa = vn^2/2 + |P_Be|^2/(2*7)
    a=0.5+1/14; b=-vp*np.cos(th)/7; c=vp**2/14-(Kv-Qa)
    disc=b*b-4*a*c
    if disc<0: return []
    r=[(-b+s*np.sqrt(disc))/(2*a) for s in (1,-1)]
    return [0.5*x*x for x in r if x>0]
print('brute 0deg',kn(0.0))
ths=np.linspace(0,np.pi,200001); ok=[t for t in ths if len(kn(t))>0]; print('brute max angle deg',np.degrees(max(ok)))
print('below K_up: any backward? K=1.91 ->', end=' ')
Kv=1.91; vp=np.sqrt(2*Kv)
def anyback(Kv):
    vp=np.sqrt(2*Kv); a=0.5+1/14; b=vp/7; c=vp**2/14-(Kv-Qa)  # th=pi
    d=b*b-4*a*c; return d>=0 and (-b+np.sqrt(max(d,0)))/(2*a)>0
print(anyback(1.91), ' K=1.93 ->',anyback(1.93))

# ---- new (4): general sin(theta_max), K_pm, limits; exothermic case ----
ratio=sp.simplify((sp.Rational(7,8)*(sp.Rational(7,8)*K-q))/(K/64))
print('w^2/V^2 =',sp.expand(ratio))
s_=sp.sqrt(49-56*q/K)
print('at K_th:',sp.simplify(s_.subs(K,Kth)),' at K_up:',sp.simplify(s_.subs(K,Kup)))
Kp_=K/64*(1+s_)**2; Km_=K/64*(1-s_)**2
print('K+ at K_up:',sp.simplify(Kp_.subs(K,Kup)),' vs K_up/16:',sp.simplify(Kup/16))
print('K- at K_up:',sp.simplify(Km_.subs(K,Kup)),'  K+- at K_th:',sp.simplify(Kp_.subs(K,Kth)),sp.simplify(Km_.subs(K,Kth)),' K_th/64=',Kth/64)
# compare general formula with brute-force at a few K in (K_th,K_up)
for Kv in [1.885,1.90,1.915]:
    vp=np.sqrt(2*Kv)
    def kn0(Kv):
        vp=np.sqrt(2*Kv); a=0.5+1/14; b=-vp/7; c=vp**2/14-(Kv-Qa); D=b*b-4*a*c
        return sorted([0.5*((-b+sg*np.sqrt(D))/(2*a))**2 for sg in (1,-1)])
    sv=float(s_.subs({K:Kv,q:Qa}))
    print(' K=',Kv,' formula K-,K+ =',Kv/64*(1-sv)**2,Kv/64*(1+sv)**2,' brute',kn0(Kv))
# exothermic: Q>0 -> w^2/V^2 = 49 + 56Q/K > 1
Qp=sp.symbols('Qp',positive=True)
rex=sp.expand((sp.Rational(7,8)*(sp.Rational(7,8)*K+Qp))/(K/64)); print('exothermic w^2/V^2 =',rex,' >1 always:',sp.simplify(rex-1))

# 登録した答えとの照合（実験室系の運動量・エネルギー保存から解き直す。質量 p=n=1, Li=Be=7）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_x,_C,_s,_Q=sp.symbols('x C s Q',positive=True)                 # x: 中性子の速さ、C=cosθ
_sig=lambda x,n: float(f'{float(x):.{n-1}e}')
_th=lambda mb: sp.solve(sp.Eq(K-q,2*mb*K/(2*8)),K)[0]            # 反応後の運動エネルギーの最小値 P²/(2・8)、P²=2 mb K
_kth,_kLi=_th(1),_th(7)
_vp=sp.sqrt(2*K); _lab=sp.Poly(sp.expand(_x**2/2+(_vp**2-2*_vp*_x*_C+_x**2)/14-(K-q)),_x); _a,_b,_c=_lab.all_coeffs()
_dsc=sp.expand(_b**2-4*_a*_c)
_xt=sp.simplify((-_b/(2*_a)).subs({_C:1,K:_kth})); assert sp.simplify(_dsc.subs({_C:1,K:_kth}))==0      # しきい値では θ=0 の重解だけ
_knt=sp.simplify(_xt**2/2)
_k1=sp.solve(_c,K)[0]                                           # C<0 で正の解をもつ ⇔ 定数項<0
_s2=sp.simplify(1-sp.solve(_dsc.subs(_C,sp.sqrt(_Q)),_Q)[0])    # 判別式=0 から sin²θmax
_qs=sp.solve(sp.Eq(_s2,_s**2),q)[0]
_rt=[((-_b+_g*sp.sqrt(_dsc))/(2*_a)).subs({_C:1,q:_qs})**2/2 for _g in (1,-1)]      # θ=0 の2つの解
check(__file__, [('1','K_th（値）',_sig(_kth.subs(q,Qa),3)), ('1','Li を当てるときのしきい値',_sig(_kLi.subs(q,Qa),3)),
                 ('2','中性子の運動エネルギー',_sig(_knt.subs(q,Qa)*1000,3)), ('3','K_1（値）',_sig(_k1.subs(q,Qa),3)),
                 ('4','K_+',_rt[0]), ('4','K_-',_rt[1])], vals=[{K:1.7,_s:.37}, {K:3.9,_s:.82}])
_lim=lambda X,k: X.subs({_s:sp.sqrt(_s2)}).subs(K,k)
_tex=[('1 K_th',_kth,8*q/7), ('1 Li',_kLi,8*q), ('2 K_n',_knt,_kth/64), ('3 K_1',_k1,7*q/6), ('4 sinθmax',sp.sqrt(_s2),sp.sqrt(49-56*q/K)),
      ('4 K_th で s',_lim(_s,_kth),0), ('4 K_th で K_+',_lim(_rt[0],_kth),_kth/64), ('4 K_th で K_-',_lim(_rt[1],_kth),_kth/64),
      ('4 K_1 で s',_lim(_s,_k1),1), ('4 K_1 で K_+',_lim(_rt[0],_k1),_k1/16), ('4 K_1 で K_-',_lim(_rt[1],_k1),0),
      ('4 (ii) w²/V²',sp.Rational(7,8)*(K+_Q-2*K/16)/(sp.Rational(1,2)*(_vp/8)**2),49+56*_Q/K)]       # 名前、計算、答え
for _n,_e,_w in _tex:
    for _v in ({q:1.3,K:1.505,_Q:.7},{q:.82,K:.95,_Q:2.6}): assert abs(float(sp.sympify(_e-_w).subs(_v)))<1e-9, _n
# 走査：放出できる角度の最大値、後ろ向きに出始める K、発熱なら全方向に1つずつ
def _roots(Kv_,qv,ct):
    A,B,C_=.5+1/14,-np.sqrt(2*Kv_)*ct/7,2*Kv_/14-(Kv_-qv); D=B*B-4*A*C_
    return [r for r in ((-B+g*np.sqrt(D))/(2*A) for g in (1,-1)) if r>1e-9] if D>=0 else []
_ang=np.linspace(0,np.pi,20001)
for _kv in (1.885,1.90,1.915): 
    _mx=max(t for t in _ang if _roots(_kv,Qa,np.cos(t))); assert abs(np.sin(_mx)-np.sqrt(49-56*Qa/_kv))<2e-3 and _mx<np.pi/2
_bk=lambda k: any(_roots(k,Qa,np.cos(t)) for t in _ang[10100:]); _k1v=float(_k1.subs(q,Qa)); assert not _bk(_k1v*.9995) and _bk(_k1v*1.0005)
assert not any(_roots(1.8788,Qa,np.cos(t)) for t in _ang)        # しきい値より下では出ない
for _kv in (1e-4,.01,1,50): assert all(len(_roots(_kv,-.9,np.cos(t)))==1 for t in _ang[::50])
print('PHY-NUC-007：答えの式',len(_tex),'個と一致')

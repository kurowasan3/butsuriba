# O20243-1 neutron moderation: elastic scattering off nucleus mass A m, isotropic in CM
import sympy as sp, numpy as np
A,v,Phi=sp.symbols('A v Phi',positive=True)
VG=v/(A+1); u=A*v/(A+1)           # CM velocity, neutron speed in CM
vx=VG+u*sp.cos(Phi); vy=u*sp.sin(Phi)
ratio=sp.simplify((vx**2+vy**2)/v**2); print('E\'/E =',sp.factor(ratio))
print('check form:',sp.simplify(ratio-(A**2+2*A*sp.cos(Phi)+1)/(A+1)**2))
# independent check: lab-frame momentum+energy conservation for head-on (Phi=pi)
v1,V2=sp.symbols('v1 V2')
s=sp.solve([sp.Eq(v,v1+A*V2),sp.Eq(v**2,v1**2+A*V2**2)],[v1,V2])
print('head-on solutions',s, ' -> alpha=',sp.simplify(ratio.subs(Phi,sp.pi)))
al=((A-1)/(A+1))**2
x=sp.symbols('x',positive=True)
mean=sp.integrate(x,(x,al,1))/(1-al); print('mean ratio',sp.simplify(mean))
xi=-sp.integrate(sp.log(x),(x,al,1))/(1-al)
xi_ans=1+al*sp.log(al)/(1-al)
print('xi check (A=12):',float(xi.subs(A,12)),float(xi_ans.subs(A,12)))
print('xi A->1 limit:',sp.limit(xi_ans,A,1))
# Monte Carlo
rng=np.random.default_rng(1)
for Av in [1,12]:
    c=rng.uniform(-1,1,2_000_000); rr=(Av**2+2*Av*c+1)/(Av+1)**2
    print('A',Av,'MC mean',rr.mean(),'MC <ln>',np.log(rr).mean(),' alpha',((Av-1)/(Av+1))**2)
# with given table values ln2=0.693, ln10=2.303, ln11=2.398, ln13=2.565
lnal=2*(2.398-2.565); alv=(11/13)**2; print('alpha',alv,'xi from table',1+alv*lnal/(1-alv))

# ---- new (5): N'/N, Jensen inequality, heavy-nucleus limit ----
c_=(1+al)/2
diff_=sp.simplify(xi_ans+sp.log(c_))   # xi - log(2/(1+alpha)) > 0 ?
for Av in [1.0001,1.5,2,4,12,50,200,2000]:
    val=float(diff_.subs(A,Av)); print(' A=%g  xi - log(2/(1+alpha)) = %.3e   N\'/N = %.5f'%(Av,val,float((xi_ans/(-sp.log(c_))).subs(A,Av))))
dl=sp.symbols('delta',positive=True)
xi_d=1+(1-dl)*sp.log(1-dl)/dl
print('xi series in delta:',sp.series(xi_d,dl,0,3))
print('log(2/(1+alpha)) series:',sp.series(-sp.log(1-dl/2),dl,0,3))
print('N\'/N series:',sp.series(xi_d/(-sp.log(1-dl/2)),dl,0,2))
eA=sp.symbols('e_A',positive=True)  # 1/A
print('xi in 1/A:',sp.series(xi_ans.subs(A,1/eA),eA,0,2))
print('hydrogen N\'/N =',1/np.log(2))
# Monte Carlo: product of many ratios -> typical log decrement per collision = xi, not -log(mean)
for Av in [1,12]:
    Nc=400; trials=4000
    c=rng.uniform(-1,1,(trials,Nc)); rr=(Av**2+2*Av*c+1)/(Av+1)**2
    print(' A',Av,' median of -log(prod)/N =',np.median(-np.log(rr).sum(1)/Nc),' xi=',float(xi_ans.subs(A,Av)) if Av>1 else 1.0,' -log(mean)=',-np.log(rr.mean()))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_sig=lambda q,d: float(f'{float(q):.{d-1}e}')                # 有効数字 d 桁に丸める
_al,_E0,_E1,_N,_c0=sp.symbols('alpha E_0 E_1 N c',positive=True)
_VG=sp.solve(sp.Eq(1*v+A*0,(1+A)*sp.Symbol('V')),sp.Symbol('V'))[0]; _u=v-_VG      # 運動量保存、重心から見た速さ
_rat=((_VG+_u*sp.cos(Phi))**2+(_u*sp.sin(Phi))**2)/v**2
_Va=((_VG-_u/A*sp.cos(Phi))**2+(_u/A*sp.sin(Phi))**2)/v**2   # 原子核（重心系で反対向き、速さ u/A）
_hd=[q for q in s if sp.simplify(q[1])!=0][0][0]             # 実験室系の保存則だけで解いた正面衝突後の速度
_alA=sp.simplify((_hd/v)**2)
_mean=sp.integrate(_rat*sp.sin(Phi)/2,(Phi,0,sp.pi))         # 立体角で平均
_xi=sp.simplify(-sp.integrate(sp.log(x),(x,_al,1))/(1-_al))  # [α,1] の一様分布で平均
_xiH=-sp.integrate(sp.log(x),(x,0,1)); _xiC=_xi.subs(_al,_alA.subs(A,12))
_cm=sp.integrate(x/(1-_al),(x,_al,1))                        # 1回ごとの割合。E0 c^N' = E1
_Np=sp.solve(sp.Eq(sp.log(_E0)+_N*sp.log(_c0),sp.log(_E1)),_N)[0].subs(_c0,_cm)
_xi1=sp.series(sp.expand_log(_xi.subs(_al,_alA),force=True).subs(A,1/eA),eA,0,2).removeO().subs(eA,1/A)
check(__file__, [('1','V_G',_VG), ('1','u',_u), ('1',"E'/E",_rat), ('2','α',_alA), ('2','水素',_alA.subs(A,1)), ('2','炭素',_sig(_alA.subs(A,12),2)),
                 ('3','平均値',_mean), ('4','ξ',_xi), ('4','水素',_xiH), ('4','炭素',_sig(_xiC,3)), ('5',"(i) N'",_Np), ('5','(ii) ξ の近似',_xi1)],
      vals=[{A:2.7,v:1.9,Phi:.83,_al:.31,_E0:7.1,_E1:.6}, {A:8.3,v:.7,Phi:2.4,_al:.77,_E0:3.3,_E1:1.4}])
assert _sig(1+alv*lnal/(1-alv),3)==.158                      # 与えられた log11, log13 の値で計算しても同じ
assert abs(float(xi.subs(A,2000))*2000/2-1)<1e-3             # ξ≈2/A を近似しない値と比べる
for _A in (1,1.7,12):
    _p=np.linspace(0,np.pi,2001); _y=np.array([float(q) for q in sp.lambdify(Phi,_rat.subs(A,_A),'numpy')(_p)])
    assert abs(_y.min()-((_A-1)/(_A+1))**2)<1e-9 and abs(_y.max()-1)<1e-9                # E'/E の範囲は α から 1
    assert abs(float((_rat+A*_Va).subs({A:_A,Phi:.9,v:1.3}))-1)<1e-12                    # 運動エネルギーの保存
    _a=((_A-1)/(_A+1))**2; _z=np.sort((_A**2+2*_A*rng.uniform(-1,1,400000)+1)/(_A+1)**2)
    assert np.abs((_z-_a)/(1-_a)-np.linspace(0,1,len(_z))).max()<5e-3                    # 一様分布（累積分布が直線）
_del=sp.symbols('delta',positive=True)
_x2=sp.series(sp.expand_log(_xi.subs(_al,1-_del),force=True),_del,0,3).removeO(); _l2=sp.series(-sp.log(_cm.subs(_al,1-_del)),_del,0,3).removeO()
_NpN=_Np/(sp.log(_E0/_E1)/_xi)
_NpNH=(_Np.subs(_al,0)/(sp.log(_E0/_E1)/_xiH)).subs({_E0:7.1,_E1:.6})
_tex=[('3 平均',_cm,(1+_al)/2), ('5(i) c',sp.exp(-sp.log(_E0/_E1)/_Np),(1+_al)/2), ('5(ii) ξ',_x2,_del/2+_del**2/6), ('5(ii) log',_l2,_del/2+_del**2/8), ("5(ii) N'/N 水素",_NpNH,1/sp.log(2)), ("5(ii) N'/N 数値",_sig(_NpNH,3),1.44)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in ({_al:.31,_del:.27,_E0:7.1,_E1:.6},{_al:.77,_del:.64,_E0:3.3,_E1:1.4}):
        _p,_q=float(sp.sympify(_c).subs(_s)),float(sp.sympify(_f).subs(_s)); assert abs(_p-_q)<=1e-9*abs(_q), (_n,_p,_q)
_fr=[float(_NpN.subs({_E0:7.1,_E1:.6}).subs(_al,sp.Rational(j,100)).evalf(30)) for j in range(1,100)]
assert min(_fr)>1 and all(p>q for p,q in zip(_fr,_fr[1:])) and _fr[-1]-1<1e-3            # つねに N'>N、α→1 で比は1へ

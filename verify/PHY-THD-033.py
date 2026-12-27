# O20063-1 : スターリングサイクルの蓄熱器（定常状態・回収率の上限・向流配置）
import sympy as sp, numpy as np
c,K,TH,TL,n,R,r=sp.symbols('c K T_H T_L n R r',positive=True)
th,tc=sp.symbols('theta_h theta_c')
sol=sp.solve([sp.Eq(th,(c*TH+K*tc)/(c+K)),sp.Eq(tc,(c*TL+K*th)/(c+K))],[th,tc])
print('(1) theta_h=',sp.factor(sol[th]),' theta_c=',sp.factor(sol[tc]))
QR=sp.factor(c*(sol[tc]-TL)); f=sp.factor(QR/(c*(TH-TL)))
print('(2) Q_R=',QR,' fraction=',f,' limit K->oo:',sp.limit(f,K,sp.oo))
# 吸収熱と効率
Qin=n*R*TH*sp.log(r)+c*(TH-sol[tc]); W=n*R*(TH-TL)*sp.log(r)
e=sp.simplify(W/Qin); print('(3) e=',e)
# 数値反復で定常状態を確認
cv,Kv,THv,TLv=1.0,2.5,600.,300.
treg=450.
for i in range(200):
    a=(cv*THv+Kv*treg)/(cv+Kv); treg=a      # 冷却時に接触
    b=(cv*TLv+Kv*treg)/(cv+Kv); treg=b      # 加熱時に接触
print('iterate:',a,b,' formula:',float(sol[th].subs({c:cv,K:Kv,TH:THv,TL:TLv})),float(sol[tc].subs({c:cv,K:Kv,TH:THv,TL:TLv})))
# (4)(5) N個の蓄熱器: 定常状態の連立方程式を有限Kで解き K->oo
def steady(N,order):
    # temps after cooling contact h_i, after heating contact c_i ; regenerator states
    # cooling: gas T_H -> R_1 -> R_2 ... -> R_N ; heating: order list of indices
    Th=sp.symbols('h0:%d'%N); Tc=sp.symbols('k0:%d'%N)
    eqs=[]
    g=TH
    # reg i before cooling contact has temp Tc[i] (left after heating), after = Th[i]
    for i in range(N):
        new=(c*g+K*Tc[i])/(c+K); eqs.append(sp.Eq(Th[i],new)); g=Th[i]
    g=TL
    for i in order:
        new=(c*g+K*Th[i])/(c+K); eqs.append(sp.Eq(Tc[i],new)); g=Tc[i]
    s=sp.solve(eqs,list(Th)+list(Tc),dict=True)[0]
    # recovered heat during heating = c*(g_final - TL)
    gfin=s[Tc[order[-1]]]
    frac=sp.simplify(c*(gfin-TL)/(c*(TH-TL)))
    return sp.limit(frac,K,sp.oo), s, Th, Tc
fr,s,Th,Tc=steady(2,[1,0]); print('N=2 counterflow fraction ->',fr, [sp.limit(s[t],K,sp.oo) for t in Th])
fr,s,Th,Tc=steady(2,[0,1]); print('N=2 same order fraction ->',fr, [sp.limit(s[t],K,sp.oo) for t in Th])
for N in [1,2,3,4]:
    fr,_,_,_=steady(N,list(range(N))[::-1]); print('N=',N,'counterflow ->',fr)
# 効率の極限
eN=lambda F: W/(n*R*TH*sp.log(r)+c*(TH-TL)*(1-F))
print('e(N->oo)=',sp.simplify(eN(1)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_i,_N=sp.symbols('i N',positive=True,integer=True); _A,_B=sp.symbols('A B')
# 十分大きい蓄熱器 i の温度 θ_i：1サイクルの熱の出入りが0 → (θ_{i-1}-θ_i)+(θ_{i+1}-θ_i)=0，θ_0=T_H，θ_{N+1}=T_L
_gs=_A+_B*_i
assert sp.simplify(_gs.subs(_i,_i-1)+_gs.subs(_i,_i+1)-2*_gs)==0      # 一般解は i の1次式
_ab=sp.solve([_gs.subs(_i,0)-TH,_gs.subs(_i,_N+1)-TL],[_A,_B]); _th=_gs.subs(_ab)
_fN=sp.simplify((_th.subs(_i,1)-TL)/(TH-TL))
for _k in range(1,5): assert steady(_k,list(range(_k))[::-1])[0]==_fN.subs(_N,_k)      # 有限の K の連立方程式 → K→∞ と一致
_f2,_s2,_h2,_c2=steady(2,[1,0]); _g2=steady(2,[0,1])[0]
_v=[{TH:613.,TL:287.,_N:3,c:21.,K:34.,n:1.7,R:8.31,r:2.3},{TH:450.,TL:310.,_N:8,c:13.,K:5.,n:.9,R:8.31,r:4.1}]
check(__file__, [('4','R_1の温度',sp.limit(_s2[_h2[0]],K,sp.oo)), ('4','R_2の温度',sp.limit(_s2[_h2[1]],K,sp.oo)), ('4','f_2',_f2), ('4',"f_2'",_g2),
                 ('5','f_N',_fN), ('5','熱効率の極限',eN(sp.limit(_fN,_N,sp.oo)))], vals=_v)
# 記述欄の式（c=nC_V）。蓄熱器の温度は、接触を1回ずつくり返した定常値で比べる
def _it(s):
    q=.5*(s[TH]+s[TL])
    for _ in range(2000): h=(s[c]*s[TH]+s[K]*q)/(s[c]+s[K]); q=(s[c]*s[TL]+s[K]*h)/(s[c]+s[K])
    return h,q
_tex=[]
for _s in _v:
    _h,_q=_it(_s); _qr=_s[c]*(_q-_s[TL]); assert _ok(_s[c]*(_s[TH]-_h),_qr)         # 蓄熱器がもらう熱＝返す熱
    _w=_s[n]*_s[R]*(_s[TH]-_s[TL])*float(sp.log(_s[r])); _in=_s[n]*_s[R]*_s[TH]*float(sp.log(_s[r]))+_s[c]*(_s[TH]-_q)
    _cv=c/n
    _tex+=[('1 θh',_h,((c+K)*TH+K*TL)/(c+2*K),[_s]), ('1 θc',_q,((c+K)*TL+K*TH)/(c+2*K),[_s]), ('2 QR',_qr,c*K*(TH-TL)/(c+2*K),[_s]),
           ('2 f',_qr/(_s[c]*(_s[TH]-_s[TL])),K/(c+2*K),[_s]),
           ('3 e',_w/_in,R*(TH-TL)*sp.log(r)/(R*TH*sp.log(r)+_cv*(TH-TL)*(c+K)/(c+2*K)),[_s])]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _v:                            # f は K とともに増えるが 1/2 を超えない
    _f=[float(f.subs({**_s,K:_k})) for _k in np.logspace(-2,6,60)]; assert all(np.diff(_f)>0) and _f[-1]<.5
assert sp.limit(f,K,sp.oo)==sp.Rational(1,2)
print('PHY-THD-033：記述欄の式',len(_tex),'個と一致')

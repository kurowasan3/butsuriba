# P87-1: 親子崩壊 A→B→C, B の放射能だけを測る．遅い時刻の半減期は長い方，ピーク時刻で親子を判定
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
t,lA,lB,N0=sp.symbols('t lambda_A lambda_B N_0',positive=True)
C=sp.symbols('C')
NB=C*(sp.exp(-lA*t)-sp.exp(-lB*t))
eq=sp.simplify(sp.diff(NB,t)-(lA*N0*sp.exp(-lA*t)-lB*NB))
print('C =',sp.solve(eq,C))
RA0=1.00e4; TL=8.0; lL=np.log(2)/TL; ratio=1.33e4/1.00e4
# 仮説(i) 親が長寿命: λA=λL, λB/(λB-λA)=ratio
lB1=ratio*lL/(ratio-1); print('(i) TB',np.log(2)/lB1)
# 仮説(ii) 娘が長寿命: λB=λL, λB/(λA-λB)=ratio → λA=λL(1+1/ratio)
lA2=lL*(1+1/ratio); print('(ii) TA',np.log(2)/lA2)
def tm(a,b): return np.log(b/a)/(b-a)
print('tm (i)',tm(lL,lB1),' (ii)',tm(lA2,lL))
# 厳密値（ratio=4/3）
r=4/3; lB1e=r*lL/(r-1); lA2e=lL*(1+1/r)
print('exact: (i) TB',np.log(2)/lB1e,'tm',tm(lL,lB1e),' (ii) TA',np.log(2)/lA2e,'tm',tm(lA2e,lL))
# 数値積分で (i) を確認
la,lb=lL,lB1e
sol=solve_ivp(lambda tt,y:[-la*y[0],la*y[0]-lb*y[1]],[0,60],[RA0/la,0],dense_output=True,rtol=1e-10,atol=1e-6)
ts=np.linspace(0,60,600001); RB=lb*sol.sol(ts)[1]
k=np.argmax(RB); print('numeric peak t',ts[k],'RB',RB[k],'RA there',la*sol.sol(ts[k])[0])
# 遅い時刻の半減期
y40=lb*sol.sol(40)[1]; y48=lb*sol.sol(48)[1]; print('late halving ratio',y48/y40)
print('extrapolated intercept',y40*np.exp(la*40))

# ---- new (4): R_B/R_A, equilibrium limits, degenerate limit ----
Cv=lA*N0/(lB-lA)
NBs=Cv*(sp.exp(-lA*t)-sp.exp(-lB*t)); NAs=N0*sp.exp(-lA*t)
ratio_s=sp.simplify(lB*NBs/(lA*NAs))
print('R_B/R_A - formula =',sp.simplify(ratio_s-lB/(lB-lA)*(1-sp.exp(-(lB-lA)*t))))
# numeric: case lA<lB -> 4/3 (matches intercept ratio); case lA>lB -> grows
print('ratio late (i):',float(ratio_s.subs({lA:lL,lB:4*lL,t:200})),' intercept ratio',4/3)
print('ratio late (ii)-type lA>lB:',[float(ratio_s.subs({lA:2*lL,lB:lL,t:tt})) for tt in (20,50,100)])
print('secular: lA=1e-4 lB=1, t=50:',float(ratio_s.subs({lA:1e-4,lB:1,t:50})))
lam,eta=sp.symbols('lambda eta',positive=True)
lim=sp.limit(NBs.subs({lA:lam,lB:lam+eta}),eta,0); print('degenerate N_B =',sp.simplify(lim))
print('ODE check:',sp.simplify(sp.diff(lim,t)-(lam*N0*sp.exp(-lam*t)-lam*lim)))
print('t_m:',sp.solve(sp.diff(lim,t),t),' limit of general t_m:',sp.limit(sp.log((lam+eta)/lam)/eta,eta,0))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_rd=lambda x,k: float(f'{float(x):.{k-1}e}')                                    # 有効数字 k 桁に丸める
from scipy.optimize import brentq
_C=sp.solve(eq,C)[0]                                                    # 微分方程式から決めた C
_NB=NB.subs(C,_C); _NA=N0*sp.exp(-lA*t)
_l=sp.symbols('lambda',positive=True); _d=sp.symbols('delta',positive=True)
_N1=sp.limit(_NB.subs({lA:_l,lB:_l+_d}),_d,0); _t1=sp.solve(sp.diff(_N1,t),t)[0]
# (3) T_A/T_B を総当たりし、直線の延長の値/R_A0=|λB/(λB-λA)|=1.33、長い方の半減期 8.0 h に合う組をすべて出す
_ic=lambda u: 1/abs(1-np.exp(u))-1.33                                       # u=ln(λA/λB)
_g=np.linspace(-6,6,24001); _g=_g[np.abs(_g)>1e-4]; _y=_ic(_g)
_rt=[brentq(_ic,a,b) for a,b,p,q in zip(_g[:-1],_g[1:],_y[:-1],_y[1:]) if p*q<0 and a*b>0]; assert len(_rt)==2
_pair=[(8.0,8.0*np.exp(u)) if u<0 else (8.0*np.exp(-u),8.0) for u in _rt]   # (T_A,T_B)、遅い時刻の傾きは長い方
def _peak(TA,TB):                                                          # 微分方程式を数値で解いたときの R_B の最大の時刻と、延長の値
    a,b=np.log(2)/TA,np.log(2)/TB
    ev=lambda tt,y:a*y[0]-b*y[1]
    s=solve_ivp(lambda tt,y:[-a*y[0],a*y[0]-b*y[1]],[0,120],[1/a,0],events=ev,rtol=1e-11,atol=1e-14,dense_output=True)
    y1,y2=b*s.sol(100.)[1],b*s.sol(108.)[1]
    return s.t_events[0][0],y2/y1,y1*2**(100/8.0)
_pk=[_peak(*q) for q in _pair]; print('(T_A,T_B) の候補',_pair,' t_m',[q[0] for q in _pk])
assert all(abs(q[1]-.5)<1e-3 and abs(q[2]-1.33)<5e-3 for q in _pk)         # 8.0 h ごとに半分、延長 1.33
_ok3=[q for q,w in zip(_pair,_pk) if round(w[0],1)==5.3]; assert len(_ok3)==1
_R=lB*_NB/(lA*_NA)
check(__file__, [('1','C',_C), ('3','(iii) T_A',_rd(_ok3[0][0],2)), ('3','(iii) T_B',_rd(_ok3[0][1],2)), ('4','R_B/R_A',_R), ('4','N_B',_N1), ('4','t_m',_t1)],
      vals=[{lA:.31,lB:.83,N0:2.7,t:1.9,_l:.47},{lA:1.21,lB:.38,N0:.64,t:.77,_l:1.6}])
_vs=[{lA:.31,lB:.83,N0:2.7,t:1.9},{lA:1.21,lB:.38,N0:.64,t:.77}]
_oth=[q for q in _pair if q not in _ok3][0]
_vL=[{lA:.31,lB:.83},{lA:.07,lB:1.9}]
_R8=(lB*_NB/(lA*_NA)).subs(t,60)                                           # 十分に時間がたったとき
_tab=[('1 dN_B/dt',sp.diff(_NB,t),lA*N0*sp.exp(-lA*t)-lB*_NB,_vs),
      ('3 (ii) T_A 1組目',_rd(_ok3[0][0],2),8.0,[{}]), ('3 (ii) T_B 1組目',_rd(_ok3[0][1],2),2.0,[{}]), ('3 (ii) T_A 2組目',_rd(_oth[0],2),4.6,[{}]), ('3 (ii) T_B 2組目',_rd(_oth[1],2),8.0,[{}]),
      ('4 極限',_R8,lB/(lB-lA),_vL), ('4 永続平衡',_R8.subs({lA:1e-8,lB:1}),1,[{}])]
_cmp(_tab)
for _s in _vs:                                                             # N_B を数値で確かめる、(2) 最大で λA N_A=λB N_B
    a,b,q=_s[lA],_s[lB],_s[N0]
    _y=solve_ivp(lambda tt,y:[-a*y[0],a*y[0]-b*y[1]],[0,_s[t]],[q,0],rtol=1e-11,atol=1e-13).y[:,-1]; assert _ok(_y[1],_NB.subs(_s))
    _tp=brentq(lambda tt:-a*np.exp(-a*tt)+b*np.exp(-b*tt),1e-3,30); assert _ok((lA*_NA).subs(t,_tp).subs(_s),(lB*_NB).subs(t,_tp).subs(_s))
assert _ok3[0][0]>_ok3[0][1]                                               # 8.0 h は親 A の半減期（学生の考えは誤り）
_q=[float(_R.subs({lA:1.21,lB:.38,t:x})) for x in (5,20,60)]; assert _q[0]<_q[1]<_q[2] and _q[2]>1e15     # λA>λB では限りなく大きくなる
print('PHY-NUC-012：答えの式',len(_tab),'個と一致')

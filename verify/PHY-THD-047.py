# S0209-1 verification: piston between gas A (cooled) and substance B (vapor+liquid at fixed T_B)
import sympy as sp, numpy as np
from scipy.optimize import brentq
S,H,M,g,R,TB,ps,nA,nB,TA,h,L,T0=sp.symbols('S H M g R T_B p_s n_A n_B T_A h L T_0',positive=True)
p1=ps-M*g/S
# coexistence branch
h_co=H-nA*R*TA/(p1*S)
hstar=nB*R*TB/(ps*S)
T1=sp.solve(sp.Eq(h_co,hstar),TA)[0]
print('T1 =',sp.factor(T1))
# after liquid gone: pB = nB R TB/(S h);  pA = nA R TA/(S(H-h)); pB S = pA S + Mg
TA_h=sp.solve(sp.Eq(nB*R*TB/h, nA*R*TA/(H-h)+M*g),TA)[0]
print('TA(h) =',sp.factor(TA_h))
print('continuity at h*:',sp.simplify(TA_h.subs(h,hstar)-T1))
# slopes
s_above=sp.diff(h_co,TA)
s_below=1/sp.diff(TA_h,h).subs(h,hstar)
ratio=sp.simplify(s_below/s_above)
print('slope ratio below/above =',sp.factor(ratio))
cand=p1/(p1+(H-hstar)*ps/hstar)
print('check ratio form:',sp.simplify(ratio-cand))
cand2=hstar*(ps*S-M*g)/(ps*S*H-M*g*hstar)
print('check ratio form2:',sp.simplify(ratio-cand2))
# heat absorbed by B from bath during T0->T1: L * (nB - ps S h0/(R TB))
h0=h_co.subs(TA,T0)
dn=sp.simplify(nB-ps*S*h0/(R*TB)); print('evaporated moles =',sp.factor(dn))
dn_alt=sp.simplify(ps*S*(hstar-h0)/(R*TB)); print('check',sp.simplify(dn-dn_alt))
dn_form=nA*ps*(T0-T1)/(p1*TB)
print('form nA ps (T0-T1)/(p1 TB):',sp.simplify(dn-dn_form))
# numeric equilibrium solve for several TA, compare with branches
vals={S:0.01,H:1.0,M:20.0,g:9.8,R:8.31,TB:300.0,ps:1.0e5,nA:0.15,nB:0.12}
f=lambda e: float(e.subs(vals))
hs=f(hstar); T1n=f(T1); print('h*',hs,'T1',T1n, 'hinf',f(nB*R*TB/(M*g)))
def equil(TAv):
    # unknown h, nv; if liquid present pB=ps
    hco=f(h_co.subs(TA,TAv))
    if hco<=hs: return hco
    # gas branch: solve force balance
    F=lambda hh: f(nB*R*TB/hh)-(f(nA*R*TAv)/(f(H)-hh)+f(M*g))
    return brentq(F,hs*0.999,f(H)-1e-9)
for TAv in [500,400,T1n*1.0001,T1n*0.9999,200,100,10,1]:
    hh=equil(TAv)
    print(TAv, hh, 'TA(h) check', f(TA_h.subs(h,hh)) if hh>hs else 'co')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
_x=sp.Symbol('x',positive=True); _K=nB*R*TB
_pA=sp.solve(sp.Eq(ps*S,_x*S+M*g),_x)[0]                                     # ピストンのつり合い（上が A）
_hc=sp.solve(sp.Eq(_pA*S*(H-_x),nA*R*TA),_x)[0]                              # A の状態方程式
_h1=sp.solve(sp.Eq(ps*S*_x,_K),_x)[0]                                        # 液体がちょうど無くなる高さ
_T1=sp.solve(sp.Eq(_hc,_h1),TA)[0]
_vs=[{S:.013,H:1.1,M:21.,g:9.8,R:8.31,TB:307.,ps:1.03e5,nA:.37,nB:.127,TA:151.,h:.83,L:4.1e4,T0:350.},     # n_B R T_B > MgH
     {S:.021,H:1.7,M:47.,g:9.8,R:8.31,TB:291.,ps:.61e5,nA:.37,nB:.143,TA:211.,h:.61,L:3.7e4,T0:420.}]     # n_B R T_B < MgH
assert _K.subs(_vs[0])>(M*g*H).subs(_vs[0]) and _K.subs(_vs[1])<(M*g*H).subs(_vs[1])
assert all((ps*S-M*g).subs(_s)>0 and 0<_T1.subs(_s)<_s[T0] and _hc.subs(TA,T0).subs(_s)>0 for _s in _vs)
_QA=sp.Rational(3,2)*nA*R*(T0-T1)+_pA*S*(_hc.subs(TA,T1)-_hc.subs(TA,T0))    # 放熱＝内部エネルギーの減少＋された仕事
_QB=L*(ps*S*(_hc.subs(TA,T1)-_hc.subs(TA,T0)))/(R*TB)                        # L×増えた蒸気の物質量
check(__file__, [('1','p_A',_pA), ('3','T_A',TA_h), ('5','Q_A',_QA)], vals=[{**_s,'T_1':float(_T1.subs(_s))} for _s in _vs])
_w1=(ps*S-M*g)*(ps*S*H-_K)/(nA*R*ps*S)
_dn=lambda s,d: (_hs(s,float(_T1.subs(s))+d)-_hs(s,float(_T1.subs(s))))/d
def _hs(s,t):                                                               # つり合いの h を直接解く（B の圧力は min(ps, n_B R T_B/Sh)）
    F=lambda z: min(s[ps],s[nB]*s[R]*s[TB]/(s[S]*z))*s[S]-s[M]*s[g]-s[nA]*s[R]*t/(s[H]-z)
    z=np.linspace(1e-6,1-1e-12,4001)*s[H]; v=np.array([F(q) for q in z]); i=np.nonzero(v[:-1]*v[1:]<0)[0]
    if len(i)==0: return s[H]                                               # 上端の 1e-12 以内
    assert len(i)==1; return brentq(F,z[i[0]],z[i[0]+1],xtol=1e-15,rtol=1e-14)
_cmp([('1 h',_hc,H-nA*R*TA/(ps*S-M*g),[{**_s,TA:_s[T0]*.97} for _s in _vs]), ('2 T_1',_T1,_w1,_vs),
      ('4 比',s_below/s_above,_h1*(ps*S-M*g)/(ps*S*H-M*g*_h1),_vs), ('5 Q_B',_QB,nA*ps*S*L*(T0-_w1)/((ps*S-M*g)*TB),_vs)])
for _s in _vs:
    _t=float(_T1.subs(_s)); assert _ok(_hs(_s,_t*1.05),_hc.subs({**_s,TA:_t*1.05})) and _ok(TA_h.subs({**_s,h:_hs(_s,_t*.6)}),_t*.6)
    _up,_dw=_dn(_s,1e-3*_t),_dn(_s,-1e-3*_t); assert _up<0 and _dw<0 and abs(_dw)<abs(_up) and _ok(_dw/_up,(s_below/s_above).subs(_s),5e-3)
    _K0=float(_K.subs(_s)); _MgH=_s[M]*_s[g]*_s[H]                         # T_A→0 の極限（大・小・等しい）
    for _nb,_li in ((_s[nB],None),(_s[nB]*_MgH/_K0,_s[H]),(_s[nB]*_MgH/_K0*.6,.6*_s[H]),(_s[nB]*_MgH/_K0*1.2,_s[H])):
        _z={**_s,nB:_nb}; _li=_li or min(_s[H],_K0/(_s[M]*_s[g])); assert _ok(_hs(_z,1e-7),_li,1e-3)

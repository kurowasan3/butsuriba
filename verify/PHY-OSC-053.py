# S0123-1 verification: spring anchored at height h (< l0) above smooth floor
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
x,h,l0,k,m,g,b=sp.symbols('x h l0 k m g b',positive=True)
L=sp.sqrt(h**2+x**2)
U=k*(L-l0)**2/2
F=-sp.diff(U,x)          # horizontal force, +x outward
print('F =',sp.simplify(F), ' (expected -k(1-l0/L)x)')
print('check F:',sp.simplify(F+k*(1-l0/L)*x))
N=m*g-k*(L-l0)*h/L
a0=sp.sqrt(l0**2-h**2)
# stiffness at a0
K=sp.simplify(sp.diff(U,x,2).subs(x,a0))
print('K(a0)=',K,' expected k a0^2/l0^2 :',sp.simplify(K-k*a0**2/l0**2))
print('U\'\'(0)=',sp.simplify(sp.diff(U,x,2).subs(x,0)),' (negative => unstable)')
# crossing threshold
bc=2*sp.sqrt(l0*(l0-h))
print('L(bc)=',sp.simplify(sp.sqrt(h**2+bc**2)),' expected 2l0-h')
# speed at O
Lb=sp.symbols('L_b',positive=True)
v0sq=(k/m)*((Lb-l0)**2-(l0-h)**2)
print('v0^2 =',sp.factor(v0sq),'  = (k/m)(Lb-h)(Lb-2l0+h)')
print(sp.simplify(v0sq-(k/m)*(Lb-h)*(Lb-2*l0+h)))
# min mg
mgmin=k*h*(1-l0/(2*l0-h))
print('mg_min =',sp.simplify(mgmin))
Lmax=l0/(1-m*g/(k*h))
vmax2=sp.simplify((k/m)*(Lmax-h)*(Lmax-2*l0+h))
print('Lmax =',sp.simplify(Lmax),' vmax^2=',sp.factor(vmax2))

# numerics
vals=dict(h=1.0,l0=1.5,k=40.0,m=1.5,g=9.8)
hh,ll,kk,mm,gg=vals['h'],vals['l0'],vals['k'],vals['m'],vals['g']
a0n=np.sqrt(ll**2-hh**2); bcn=2*np.sqrt(ll*(ll-hh))
def rhs(t,y):
    X,V=y; Ln=np.sqrt(hh**2+X**2); return [V,-kk*(1-ll/Ln)*X/mm]
# small oscillation period
sol=solve_ivp(rhs,[0,20],[a0n+1e-3,0],rtol=1e-11,atol=1e-13,dense_output=True,max_step=0.01)
t=sol.t; X=sol.y[0]-a0n
from scipy.optimize import brentq
zc=[brentq(lambda tt: sol.sol(tt)[0]-a0n,t[i-1],t[i]) for i in range(1,len(t)) if X[i-1]>0 and X[i]<=0]
print('period num',zc[1]-zc[0],' theory',2*np.pi*ll/a0n*np.sqrt(mm/kk))
for bn in [bcn*1.05,bcn*0.95]:
    Lbn=np.sqrt(hh**2+bn**2)
    print('b=%.4f, N at release=%.3f'%(bn,mm*gg-kk*(Lbn-ll)*hh/Lbn))
    sol=solve_ivp(rhs,[0,10],[bn,0],rtol=1e-11,atol=1e-13,max_step=0.002)
    Xs=sol.y[0]
    if Xs.min()<0:
        i=np.argmin(abs(Xs)); print(' crosses; speed at O num',abs(sol.y[1][i]),' theory',np.sqrt(kk/mm*(Lbn-hh)*(Lbn-2*ll+hh)))
        print(' min x',Xs.min(),' expected -b',-bn)
    else:
        print(' no cross; min x num',Xs.min(),' theory b\'',np.sqrt((2*ll-Lbn)**2-hh**2))
    # N along path minimum
    Ln=np.sqrt(hh**2+Xs**2); Nn=mm*gg-kk*(Ln-ll)*hh/Ln
    print(' min N along path',Nn.min())
print('mg_min num',kk*hh*(ll-hh)/(2*ll-hh), ' mg=',mm*gg)
Lmx=ll/(1-mm*gg/(kk*hh)); print('Lmax',Lmx,' vmax',np.sqrt(kk/mm*(Lmx-hh)*(Lmx-2*ll+hh)))
# check vmax by direct: release at Lmax -> N=0 exactly
bmx=np.sqrt(Lmx**2-hh**2)
sol=solve_ivp(rhs,[0,10],[bmx,0],rtol=1e-11,atol=1e-13,max_step=0.002)
i=np.argmin(abs(sol.y[0])); print(' num speed at O from Lmax',abs(sol.y[1][i]))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_vals=[{h:.83,l0:1.31,k:37.,m:1.7,g:9.8,x:.47,b:1.75,Lb:0}, {h:1.4,l0:1.9,k:21.,m:2.6,g:9.8,x:2.2,b:2.05,Lb:0}]
for _s in _vals: _s[Lb]=float(sp.sqrt(h**2+b**2).subs(_s))
_l=sp.symbols('_l',positive=True); _Us=k*(_l-l0)**2/2        # ばねの長さ _l で表したエネルギー
_x0=[z for z in sp.solve(sp.Eq(L**2,l0**2),x)][0]            # 自然長になる位置
_T=2*sp.pi/sp.sqrt(sp.diff(U,x,2).subs(x,_x0)/m)
check(__file__, [('2','T',_T)], vals=_vals)
_Nl=m*g-k*(_l-l0)*h/_l                                       # 鉛直方向のつり合い（ばねの力の鉛直成分は (h/L) 倍）
_Lc=[z for z in sp.solve(sp.Eq(_Us,_Us.subs(_l,h)),_l) if sp.simplify(z-h)!=0][0]      # O でちょうど止まる放し方
_vO=sp.sqrt(2*(_Us.subs(_l,Lb)-_Us.subs(_l,h))/m)
_Lt=[z for z in sp.solve(sp.Eq(_Us,_Us.subs(_l,Lb)),_l) if sp.simplify(z-Lb)!=0][0]    # 折り返しでのばねの長さ
_mg=sp.solve(_Nl.subs(_l,_Lc),m)[0]*g; _Lm=sp.solve(_Nl,_l)[0]; _LM=k*h*l0/(k*h-m*g)
_tex=[('1 F',F,-k*(1-l0/L)*x), ('1 N',_Nl.subs(_l,L),m*g-k*h*(1-l0/L)), ('1 位置',_x0,sp.sqrt(l0**2-h**2)), ('3 Lb',_Lc,2*l0-h), ('3 b',sp.sqrt(_Lc**2-h**2),2*sp.sqrt(l0*(l0-h))),
      ('5 mg',_mg,k*h*(l0-h)/(2*l0-h)), ('5 Lm',_Lm,_LM), ('5 最大',_vO.subs(Lb,_Lm),sp.sqrt(k/m*(_LM-h)*(_LM-2*l0+h)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_sO,_sT=[{**_s,Lb:float(2*l0.subs(_s)-h.subs(_s))*f_} for _s in _vals for f_ in (1.1,1.2)],[{**_s,Lb:float(l0.subs(_s)+(l0-h).subs(_s)*f_)} for _s in _vals for f_ in (.4,.8)]
_tx2=[('3 vO',_vO,sp.sqrt(k/m*(Lb-h)*(Lb-2*l0+h)),_sO), ('4 折り返し',sp.sqrt(_Lt**2-h**2),sp.sqrt((2*l0-Lb)**2-h**2),_sT)]      # O を通る場合，通らない場合
for _n,_c,_f,_vs in _tx2:
    for _s in _vs: assert _ok(_f.subs(_s),_c.subs(_s)), _n
for _s in _vals:
    assert abs(F.subs(x,0).subs(_s))<1e-12 and sp.diff(U,x,2).subs(x,0).subs(_s)<0<sp.diff(U,x,2).subs(x,_x0).subs(_s)      # 不安定，安定
    assert sp.diff(_Nl,_l).subs({**_s,_l:1.7*_s[l0]})<0       # N は L とともに減る → L≦L_b の間は放した瞬間が最小
    assert _Nl.subs(_l,_Lc).subs({**_s,m:1.03*float((_mg/g).subs(_s))})>0>_Nl.subs(_l,_Lc).subs({**_s,m:.97*float((_mg/g).subs(_s))})
    _hv={**_s,m:_s[k]*_s[h]/_s[g]}; assert min(_Nl.subs({**_hv,_l:_q}) for _q in (1,3,30,3000))>0 and _vO.subs({**_hv,Lb:3000})>50*_vO.subs({**_hv,Lb:30})      # mg=kh：離れず，速さに上限なし
_nv={h:hh,l0:ll,k:kk,m:mm,g:gg}
_numc=[('T',zc[1]-zc[0],_T.subs(_nv),1e-5), ('折り返し',Xs.min(),sp.sqrt(_Lt**2-h**2).subs(Lb,Lbn).subs(_nv),1e-6), ('vmax',abs(sol.y[1][i]),_vO.subs(Lb,_Lm).subs(_nv),1e-5),
       ('N の最小',Nn.min(),_Nl.subs(_l,Lbn).subs(_nv),1e-6)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）

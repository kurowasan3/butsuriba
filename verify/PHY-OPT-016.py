# P51-1: grating with two slits per period (amplitudes 1 and r, offset s)
import sympy as sp, numpy as np
r,c,m,u=sp.symbols('r c m u',real=True)
Im=1+r**2+2*r*sp.cos(2*sp.pi*m*u)   # u=s/d
print('I0=',sp.factor(Im.subs(m,0)))
# s=d/3, r=1
print('s=d/3,r=1: I_m/I_0 for m=0..6:',[sp.nsimplify(Im.subs({r:1,u:sp.Rational(1,3),m:k})/4) for k in range(7)])
# inverse: I1/I0=5/9, I2/I0=1/9
eqs=[sp.Eq(1+r**2+2*r*c,sp.Rational(5,9)*(1+r)**2), sp.Eq(1+r**2+2*r*(2*c**2-1),sp.Rational(1,9)*(1+r)**2)]
sols=sp.solve(eqs,[r,c],dict=True); print('solutions (r,c):',sols)
# numeric grating with N periods, exact sum at order angles
d=2e-6; lam=0.5e-6; N=200
for (rr,uu) in [(0.5,0.25),(0.5,0.75)]:
    ys=np.concatenate([np.arange(N)*d, np.arange(N)*d+uu*d]); amps=np.concatenate([np.ones(N),rr*np.ones(N)])
    def I(sinth): return abs(np.sum(amps*np.exp(-2j*np.pi*ys*sinth/lam)))**2
    I0=I(0); print('u=',uu,[round(I(k*lam/d)/I0,4) for k in range(4)])
    # check maxima positions: scan near m=1
    th=np.linspace(0.24,0.26,20001); vals=[I(t) for t in th]; print('  peak sin at',th[int(np.argmax(vals))],'expected',lam/d)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_s,_d,_l,_st=sp.symbols('s d lambda sigma',positive=True); _m=sp.symbols('m',integer=True); _r=sp.symbols('r',positive=True)
_am=1+_r*sp.exp(-sp.I*2*sp.pi/_l*_s*_st)                       # 1周期の合成（sinθ=σ、S' は s だけ経路が違う）
_Ig=sp.simplify(sp.expand(_am*sp.conjugate(_am)).rewrite(sp.cos))
_rt=(_Ig/_Ig.subs(_st,0)).subs(_st,_m*_l/_d)                   # 明線の向き dσ=mλ
_two=[sp.nsimplify(sp.simplify(_rt.subs({_r:1,_s:_d/3,_m:i}))) for i in range(1,7)]
# (3) r、s/d を総当たりで探す
_f=lambda r_,u_,i_: np.abs(1+r_*np.exp(-2j*np.pi*i_*u_))**2/(1+r_)**2
_rg=np.linspace(.0005,1,2000)[:,None]; _ug=np.linspace(.0005,.9995,1999)[None,:]
_e=np.abs(_f(_rg,_ug,1)-5/9)+np.abs(_f(_rg,_ug,2)-1/9); _ii,_jj=np.where(_e<4e-3)
from scipy.optimize import fsolve
_hit=sorted({(round(float(q[0]),6),round(float(q[1]),6)) for q in [fsolve(lambda v:[_f(v[0],v[1],1)-5/9,_f(v[0],v[1],2)-1/9],[_rg[i,0],_ug[0,j]]) for i,j in zip(_ii,_jj)] if 0<q[0]<=1 and 0<q[1]<1})
print('総当たりの解 (r, s/d)：',_hit); assert len(_hit)==2 and _hit[0][0]==_hit[1][0]
_ok=[q for q in sols if 0<q[r]<=1 and abs(q[c])<=1]; assert len(_ok)==1; _r3,_c3=_ok[0][r],_ok[0][c]        # 式で解いた r と cos(2πs/d)
_us=[sp.acos(_c3)/(2*sp.pi),1-sp.acos(_c3)/(2*sp.pi)]; assert np.allclose([(float(_r3),float(q)) for q in _us],_hit,atol=1e-5)
_i3=[sp.simplify(_rt.subs({_r:_r3,_s:q*_d,_m:3})) for q in _us]; assert _i3[0]==_i3[1]
check(__file__, [('1','I_m/I_0',_rt)]+[('2',f'm={i+1}',_two[i]) for i in range(6)]+[('3','r',_r3), ('3','s',[q*_d for q in _us]), ('4','I_3/I_0',_i3[0])],
      vals=[{_r:.37,_s:.41,_d:1.9,_m:2},{_r:.83,_s:1.07,_d:1.6,_m:5}])
assert min(_two)>0                                             # (2) 消える明線はない
# (4) s と d-s で、すべての次数の強さが同じ
assert all(abs(_f(.37,.21,i)-_f(.37,.79,i))<1e-12 for i in range(1,12))
# (1) 多数のスリットの和：強い極大は dσ=mλ だけ（s、r によらない）
for _rr,_uu in ((.5,.25),(1.,1/3),(.7,.41)):
    _q=np.linspace(-.3,3.3,36001); _N=100                      # q=dσ/λ
    _G=np.abs(np.exp(-2j*np.pi*np.outer(_q,np.arange(_N))).sum(1)*(1+_rr*np.exp(-2j*np.pi*_uu*_q)))**2/(_N*(1+_rr))**2
    _pk=_q[1:-1][(_G[1:-1]>_G[:-2])&(_G[1:-1]>=_G[2:])&(_G[1:-1]>.06)]; assert np.allclose(_pk,[0,1,2,3],atol=2e-3), _pk
    assert np.allclose([_G[np.argmin(abs(_q-i))] for i in range(4)],[_f(_rr,_uu,i) for i in range(4)],atol=1e-6)

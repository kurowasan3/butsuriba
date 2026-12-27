# J095-1: slit camera with point source at finite distance a: geometric + diffraction blur, resolution limit
import sympy as sp, numpy as np
a,f,lam,d,s=sp.symbols('a f lambda d s',positive=True)
geo=d*(a+f)/a   # rays from point source through slit edges, similar triangles
dif=2*f*lam/d   # first zeros at +-lam/d
D=geo+dif
dstar=sp.solve(sp.diff(D,d),d)[0]; Dmin=sp.simplify(D.subs(d,dstar))
print('d* =',sp.simplify(dstar),' Dmin =',Dmin)
F=a*f/(a+f); print('d*^2 - 2 lam F =',sp.simplify(dstar**2-2*lam*F))
# check geometric width by explicit rays: source at (−a, 0), slit edges at (0,±d/2), screen x=f
yedge=lambda ye: ye+ (ye-0)/a*f
print('geo width check', sp.simplify(yedge(d/2)-yedge(-d/2)-geo))
# image separation of two sources separated s: s f / a ; resolution criterion s f/a >= Dmin
smin=sp.simplify(Dmin*a/f); print('s_min =',smin)
print('limit f->oo', sp.limit(smin,f,sp.oo))
print('d/df s_min sign:', sp.simplify(sp.diff(smin,f)))
# first diffraction zero: pair rays d/2 apart, path diff d/2 sin th = lam/2 -> sin th = lam/d
vals={lam:5.0e-7,a:10.0,f:0.20}
print('d* (mm)=',float(dstar.subs(vals))*1e3,' Dmin(mm)=',float(Dmin.subs(vals))*1e3,' smin(mm)=',float(smin.subs(vals))*1e3)
print('f->oo smin (mm)=',float((2*sp.sqrt(2*lam*a)).subs(vals))*1e3)
# numeric minimization check
dd=np.linspace(1e-5,2e-3,200001); DD=dd*(10.2/10)+2*0.2*5e-7/dd; k=DD.argmin(); print('numeric d*',dd[k]*1e3,'Dmin',DD[k]*1e3)
# if f doubled -> 0.40
vals2={lam:5.0e-7,a:10.0,f:0.40}; print('f=0.4: smin(mm)=',float(smin.subs(vals2))*1e3)

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
_yo=sp.symbols('y0',real=True)
_hit=lambda ys,ye: ye+(ye-ys)*f/a                            # 光源の高さ ys、スリットの高さ ye を通る光線がスクリーンに当たる高さ
_g=sp.simplify(_hit(0,d/2)-_hit(0,-d/2)); _th=sp.symbols('theta1',positive=True)
_t1=sp.solve(sp.Eq(d/2*_th,lam/2),_th)[0]; _w=2*f*_t1          # d/2 はなれた組の経路差が半波長
_D=_g+_w; _dq=sp.solve(sp.diff(_D,d),d); assert len(_dq)==1; _dq=_dq[0]; _Dm=_D.subs(d,_dq)
_sm=sp.solve(sp.Eq(sp.Abs(_hit(_yo,0)).subs(_yo,s),_Dm),s)[0]   # 像の中心の間隔 = D_min
_si=sp.limit(_sm,f,sp.oo); _fh=sp.solve(sp.Eq(_sm**2,4*_si**2),f); assert len(_fh)==1
_vs=[{a:3.7,f:.9,lam:.013,d:.21}, {a:1.9,f:2.6,lam:.031,d:.47}]
_tex=[('1 幾何学的な幅',_g,(a+f)*d/a,_vs), ('2 θ1',_t1,lam/d,_vs), ('2 回折の幅',_w,2*f*lam/d,_vs), ('3 d*',_dq,sp.sqrt(2*a*f*lam/(a+f)),_vs),
      ('3 Dmin',_Dm,2*sp.sqrt(2*f*(a+f)*lam/a),_vs), ('3 d* F',_dq,sp.sqrt(2*lam/(1/a+1/f)),_vs), ('4 smin',_sm,2*sp.sqrt(2*a*(a+f)*lam/f),_vs),
      ('5 s∞',_si,2*sp.sqrt(2*a*lam),_vs), ('5 f',_fh[0],a/3,_vs), ('6 d*',_sig(_dq.subs(vals),2),4.4e-4,[{}]), ('6 smin',_sig(_sm.subs(vals),2),4.5e-2,[{}])]
_cmp(_tex)
for _s in _vs:                                               # s_min は f について単調に減り、s∞ より大きい
    _v=[float(_sm.subs({a:_s[a],lam:_s[lam],f:q})) for q in np.geomspace(.01,1e4,200)]; assert all(p>q for p,q in zip(_v,_v[1:])) and _v[-1]>float(_si.subs(_s))
assert _ok(dd[k],_dq.subs(vals),1e-4) and _ok(DD[k],_Dm.subs(vals))      # 数値で最小をさがす
_yy=(np.arange(20000)+.5)/20000-.5; _am=lambda q: abs(np.mean(np.exp(2j*np.pi*_yy*q)))      # スリット全体の波の和（q = d sinθ/λ）
assert _am(1.)<1e-9 and min(_am(q) for q in np.linspace(0,.98,99))>1e-2                     # 初めて暗くなるのは q=1
print('PHY-OPT-032：答えの式',len(_tex),'個と一致')

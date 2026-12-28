# J087-1: two convex lenses separated by d; magnification independence of object position (afocal), longitudinal mag, 4f relay
import sympy as sp, numpy as np
x,f1,f2,d=sp.symbols('x f1 f2 d',positive=True)
b1=f1*x/(x-f1); a2=d-b1; b2=sp.simplify(f2*a2/(a2-f2))
m=sp.simplify((-b1/x)*(-b2/a2))
print('m general =',sp.factor(m))
print('dm/dx numerator:',sp.factor(sp.numer(sp.together(sp.diff(m,x)))))
mA=sp.simplify(m.subs(d,f1+f2)); b2A=sp.simplify(b2.subs(d,f1+f2))
print('afocal m=',mA,' b2=',sp.expand(b2A))
print('db2/dx=',sp.simplify(sp.diff(b2A,x)))
f=sp.symbols('f',positive=True)
print('relay f1=f2: b2=',sp.simplify(b2A.subs({f1:f,f2:f})),' total distance x+2f+b2 =',sp.simplify(x+2*f+b2A.subs({f1:f,f2:f})))
# matrix-method cross check numeric (ray transfer)
def sysm(xv,f1v,f2v,dv):
    T=lambda L: np.array([[1,L],[0,1]]); Lm=lambda F: np.array([[1,0],[-1/F,1]])
    M=Lm(f2v)@T(dv)@Lm(f1v)@T(xv)
    # image distance z s.t. B element of T(z)M =0
    z=-M[0,1]/M[1,1]; Mt=T(z)@M; return z,Mt[0,0]
for xv in (0.05,0.12,0.3):
    z,mm=sysm(xv,0.1,0.25,0.35); print(xv,'z',z,'m',mm,' formula b2',float(b2A.subs({x:xv,f1:0.1,f2:0.25})),' m',float(mA.subs({f1:0.1,f2:0.25})))

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
_vs=[{x:.31,d:.52,f1:.13,f2:.27}, {x:.07,d:.29,f1:.11,f2:.36}]
_ds=sp.solve(sp.numer(sp.together(sp.diff(m,x))),d); assert len(_ds)==1               # m が x によらない d
_mA,_z=sp.simplify(m.subs(d,_ds[0])),sp.simplify(b2.subs(d,_ds[0]))
_dx=sp.symbols('Delta',real=True); _dz=sp.simplify(_z.subs(x,x+_dx)-_z)                # 物体を Δx 遠ざけたときの z の変化
_v3={f1:10,f2:25,_dx:.1}; _mm=float(abs(_dz.subs(_v3)))*10                              # cm → mm
_rel=x+_ds[0]+_z; _zf=sp.simplify(_z.subs({f1:f,f2:f})); _x0=sp.solve(_zf,x); assert len(_x0)==1
_vd=[{**_s,_dx:.013,f:.17} for _s in _vs]
_tex=[('1 m',m,f1*f2/(x*(d-f1-f2)-f1*(d-f2)),_vs), ('2 d',_ds[0],f1+f2,_vs), ('2 m',_mA,-f2/f1,_vs), ('3 z',_z,f2+f2**2/f1-f2**2/f1**2*x,_vs),
      ('3 動く距離',-_dz,(f2/f1)**2*_dx,_vd), ('3 数値',_mm,6.25,[{}]), ('3 数値 2桁',np.floor(_mm*10+.5+1e-9)/10,6.3,[{}]),
      ('4 距離',_rel.subs({f1:f,f2:f}),4*f,_vd), ('4 境界',_x0[0],2*f,_vd)]
_cmp(_tex)
assert all(float(_mA.subs(_s))<0 and float(_dz.subs(_s))<0 for _s in _vd)                 # 倒立、z が減る向き（物体と同じ向き）
for _s in _vs:                                               # 光線行列で像の位置と倍率を確かめる
    _Z,_M=sysm(*[_s[q] for q in (x,f1,f2,d)]); assert _ok(_Z,b2.subs(_s)) and _ok(_M,m.subs(_s))
for _X in np.arange(.0137,8,.0531):                          # f=1：距離は 4、実像（z>0）は x<2 だけ
    _Z,_M=sysm(_X,1.,1.,2.); assert _ok(_X+2+_Z,4) and _ok(_M,-1) and (_Z>0)==(_X<2)
print('PHY-OPT-027：答えの式',len(_tex),'個と一致')

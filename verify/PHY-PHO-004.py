# N59-1 X-ray steps + electron Bragg with inner potential
import numpy as np, sympy as sp
h=6.6e-34; e=1.6e-19; c=3.0e8; m=9.0e-31
th=np.radians(30); s=np.sin(th)
# (1) thresholds V_n = n*h*c/(2 e d sin) ; given step 6.2e3 V
dV=6.2e3; d=h*c/(2*e*s*dV); print('(1) d =',d)
d=2.0e-10
# (2) at 20 kV: lam_min, reflected wavelengths d*2s/n >= lam_min
lmin=h*c/(e*20e3); print('(2) lam_min',lmin, [2*d*s/n for n in range(1,10) if 2*d*s/n>=lmin])
# (3) symbolic electron condition with refraction (independent: wave-vector approach)
V,V1,n,mm,ee,hh,dd,t=sp.symbols('V V1 n m e h d theta',positive=True)
p=sp.sqrt(2*mm*ee*V); pin=sp.sqrt(2*mm*ee*(V+V1))
pz_in=sp.sqrt(pin**2-(p*sp.cos(t))**2)    # parallel component conserved
cond=sp.Eq(2*dd*pz_in, n*hh)                 # path diff 2 d sin(phi) = n lambda'
Vsol=sp.solve(cond,V)[0]; print('(3) V_n =',sp.simplify(Vsol))
K=h**2/(8*m*e*d**2); print('K =',K)
Vn=lambda n,V1: (K*n**2-V1)/s**2
print('peaks V1=15:',[(k,round(Vn(k,15),1)) for k in range(4,10)])
# brute-force numeric: wave in crystal, compute phase difference for scanned V
def phase_ok(V,V1):
    lam_in=h/np.sqrt(2*m*e*(V+V1)); pin=np.sqrt(2*m*e*(V+V1)); p=np.sqrt(2*m*e*V)
    phi=np.arccos(p*np.cos(th)/pin); return 2*d*np.sin(phi)/lam_in
Vs=np.linspace(1000,2000,200001); r=phase_ok(Vs,15.3)
print('integer crossings:',Vs[np.where(np.diff(np.floor(r))!=0)[0]])

# ---- new (4): shift -V1/sin^2(theta), direction, missing low orders ----
Vsol0=Vsol.subs(V1,0)
print('V_n(V1) - V_n(0) =',sp.simplify(Vsol-Vsol0),'  expected -V1/sin^2:',sp.simplify(Vsol-Vsol0+V1/sp.sin(t)**2))
# numeric brute force: peak positions with and without V1 at two angles
for thdeg in [30,10]:
    thr=np.radians(thdeg)
    def phase(V,V1):
        p=np.sqrt(2*m*e*V); pin=np.sqrt(2*m*e*(V+V1)); return 2*d*np.sqrt(pin**2-(p*np.cos(thr))**2)/h
    Vs2=np.linspace(1,20000,2000001)
    def crossings(V1): r=phase(Vs2,V1); return Vs2[np.where(np.diff(np.floor(r))!=0)[0]][:3]
    c0=crossings(0.0); c15=crossings(15.0)   # with V1=15 order n=1 is absent, so c15[0] is n=2
    print(' theta=%d: shifts for n=2,3:'%thdeg,c15[0]-c0[1],c15[1]-c0[2],' predicted',-15/np.sin(thr)**2)
# missing orders: n^2 K <= V1 -> no V>0 satisfies
print('K=',K,' orders missing for V1=15:',[k for k in range(1,5) if k**2*K<=15])
print('min internal normal momentum*2d/h at V->0 (=max missing n):',2*d*np.sqrt(2*m*e*15)/h)

# 登録した答えとの照合（X線は光子のエネルギーと経路差、電子は結晶内の波数ベクトルの成分から解き直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_r2=lambda z: float(f'{z:.1e}')                         # 有効数字2桁に丸める
_lm=lambda U: h*c/(e*U)                                 # 最短波長（電子のエネルギーがすべて1個の光子に）
_d=np.mean([k*_lm(k*6.2e3)/(2*np.sin(np.radians(30))) for k in (1,2,3)])      # k 番目の段：k 次の波長＝最短波長
_ls=lambda D:[2*D*.5/k for k in range(1,200) if 2*D*.5/k>=_lm(20e3)]          # (2) 次数の総当たり
assert len(_ls(_d))==3 and [_r2(z) for z in _ls(_d)]==[_r2(z) for z in _ls(_r2(_d))]      # d を丸めても丸めなくても同じ
def _ord(s,U,U1):                                       # 経路差÷結晶内の波長（整数なら強め合う）
    k0=np.sqrt(2*s['m']*s['e']*U)/s['h']; k1=np.sqrt(2*s['m']*s['e']*(U+U1))/s['h']
    kx=k0*np.cos(s['theta']); return 2*s['d']*np.sqrt(k1**2-kx**2)                        # 1/λ のベクトル。表面に平行な成分は同じ
_Vn=lambda s,U1,k=None: brentq(lambda U:_ord(s,U,U1)-(k or s['n']),1e-12,1e7,xtol=1e-12,rtol=1e-14)
_sh=lambda s: _Vn(s,0)-_Vn(s,s['V_1'])                  # (i) ずれ（正なら低い向き）
_sets=[dict(h=1.3,m=.7,e=.9,d=.41,n=3,theta=.6,V_1=.5),dict(h=.8,m=1.3,e=.6,d=.77,n=5,theta=1.1,V_1=1.7)]
for s in _sets:                                         # 低い向き。θ が小さいほど大きく、次数によらない
    _q=[_sh({**s,'theta':t}) for t in (.2,.5,.9,1.4)]; assert all(np.diff(_q)<0) and _q[-1]>0
    assert abs(_sh({**s,'n':s['n']+2})/_sh(s)-1)<1e-6
    assert _ord(s,2.,s['V_1'])>_ord(s,2.,0)             # (ii) 同じ V では、より高い次数に達する
check(__file__,[('1','d',_r2(_d)),('2','長い方から1番目',_r2(_ls(_d)[0])),('2','2番目',_r2(_ls(_d)[1])),('2','3番目',_r2(_ls(_d)[2])),
                ('3','V',lambda s:_Vn(s,s['V_1'])),('4','(i) ずれの大きさ',_sh)],vals=_sets)
_S=np.sqrt; _p0=lambda s:_ord(s,1e-13,s['V_1'])         # V→0 での次数（結晶内の垂直方向の運動量×2d/h）
_tex=[('1 次数 n の段の電圧での最短波長',lambda s:2*_d*.5/s['n'],lambda s:h*c/(e*s['n']*6.2e3)),
      ('4(i) V_n',lambda s:_Vn(s,s['V_1']),lambda s:(s['n']**2*s['h']**2/(8*s['m']*s['e']*s['d']**2)-s['V_1'])/np.sin(s['theta'])**2),
      ('4(iii) V1 の境目',lambda s:brentq(lambda U:_ord(s,1e-13,U)-s['n'],1e-9,1e5),lambda s:s['n']**2*s['h']**2/(8*s['m']*s['e']*s['d']**2)),
      ('4(iii) n の境目',_p0,lambda s:2*s['d']*_S(2*s['m']*s['e']*s['V_1'])/s['h']),
      ('4(iii) 垂直方向の運動量',lambda s:_p0(s)*s['h']/(2*s['d']),lambda s:_S(2*s['m']*s['e']*s['V_1']))]
for _m,_c,_f in _tex:                                   # 名前、計算、答え
    for s in _sets: assert abs(_f(s)/_c(s)-1)<1e-6,_m
for _U1 in (15.,40.,90.):                               # (iii) 角と電圧を走査して、現れない次数を数える（結晶は (1) のもの）
    _o=np.concatenate([_ord(dict(h=h,m=m,e=e,d=d,theta=t),np.geomspace(1e-6,1e5,20001),_U1) for t in np.radians([1,10,30,60,90])])
    assert [k for k in range(1,15) if not _o.min()<k<_o.max()]==[k for k in range(1,15) if k**2*h**2/(8*m*e*d**2)<=_U1]
print('丸める前 d, λ1〜3：',_d,_ls(_d)); print('PHY-PHO-004：記述の式',len(_tex),'個と一致')

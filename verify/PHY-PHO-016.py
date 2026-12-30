# PHY-PHO-016 検証：コンプトン散乱線のブラッグ分光器での角度分離
import sympy as sp, numpy as np
n,d,lam,th,dl=sp.symbols('n d lambda theta Delta_lambda',positive=True)
# (1) n lam = 2 d sin th を微分: n dl = 2 d cos th dth -> dth = dl/lam * tan th
dth=n*dl/(2*d*sp.cos(th))
print('(1)',sp.simplify(dth.subs(n,2*d*sp.sin(th)/lam)-dl/lam*sp.tan(th)))
lam0=71.1e-12; lc=2.43e-12; D=0.201e-9
def lamp(phi): return lam0+lc*(1-np.cos(phi))
# (2) phi=90, n=1
t0=np.arcsin(lam0/(2*D)); 
approx=lc/lam0*np.tan(t0)
t1=np.arcsin(lamp(np.pi/2)/(2*D))
print('(2) theta0 deg',np.degrees(t0),' approx dtheta deg',np.degrees(approx),' exact',np.degrees(t1-t0))
# (3) theta<=75deg
for k in range(1,7):
    s0=k*lam0/(2*D); s1=k*lamp(np.pi/2)/(2*D)
    if s1<1:
        a0=np.degrees(np.arcsin(s0)); a1=np.degrees(np.arcsin(s1)); print('  n',k,a0,a1,a1-a0, 'ok' if a1<=75 else 'over')
    else: print('  n',k,'impossible',s0,s1)
t05=np.arcsin(5*lam0/(2*D)); print('(3) approx formula n=5',np.degrees(lc/lam0*np.tan(t05)))
# (4) shifted line at 64.0 deg in 5th order
lp=2*D*np.sin(np.radians(64.0))/5; dL=lp-lam0
phi=np.degrees(np.arccos(1-dL/lc)); print('(4) dlam pm',dL*1e12,' phi',phi)
# (5) visible
r=lc/500e-9; print('(remark: visible light) rel',r,' dtheta at 75 deg (rad)',r*np.tan(np.radians(75)),' deg',np.degrees(r*np.tan(np.radians(75))))

# ---- new (5): wavelength condition for resolving Compton shift; atom recoil ----
lc_s,phi_s,tm,dth_s,lam_s=sp.symbols('lambda_C phi theta_max delta_theta lambda',positive=True)
cond=sp.solve(sp.Eq(lc_s*(1-sp.cos(phi_s))/lam_s*sp.tan(tm),dth_s),lam_s)[0]
print('lambda_max =',cond)
# illustrate: with delta_theta = 1e-3 rad, theta_max=75deg, phi=90deg
lmax=lc*(1-0)*np.tan(np.radians(75))/1e-3; print('lambda_max (dtheta=1e-3 rad) =',lmax,'m  (X-ray ok, visible 5e-7 m not)')
print('relative change visible:',lc/500e-9)
# Compton formula with recoiling mass M: derive and compare
h_,c_,Mr,E0,E1=sp.symbols('h c M E0 E1',positive=True)
# photon E0 -> E1 at angle phi on mass Mr at rest (relativistic): 1/E1 - 1/E0 = (1-cos)/(Mr c^2)
p0=E0/c_; p1=E1/c_
# energy: E0 + Mr c^2 = E1 + sqrt((Mr c^2)^2 + (p0^2+p1^2-2p0p1cos) c^2)
eq=sp.Eq((E0+Mr*c_**2-E1)**2,(Mr*c_**2)**2+(p0**2+p1**2-2*p0*p1*sp.cos(phi_s))*c_**2)
sol=sp.solve(eq,E1)[0]
dlam=sp.simplify(h_*c_/sol-h_*c_/E0); print('Delta lambda for recoil mass M =',dlam)
me=9.109e-31; Mc=12*1.6605e-27; print('m/M for carbon:',me/Mc,'  atomic shift (pm) at 90deg:',lc*me/Mc*1e12)

# 登録した答えとの照合（ブラッグの条件と、エネルギー・運動量の保存から計算し直す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_r3=lambda v: float(f'{v:.2e}')
_Dl,_e,_M,_m,_lC,_l0,_l1=sp.symbols('Delta epsilon M m lambda_C l_0 l_1',positive=True)
_ft=sp.Function('f')(_e)                                                  # sinθ/λ が一定のまま λ→λ+εΔλ としたときの θ の変化率
_dth=sp.solve(sp.diff(sp.sin(_ft)/(lam+_e*_Dl*lam),_e).subs(sp.Derivative(_ft,_e),dl).subs(_ft,th).subs(_e,0),dl)[0]
def _shift(Mx,hc=1):                                                     # 静止した質量 Mx による散乱（c=1）。反跳の運動量を成分で消去
    px,py=hc/_l0-hc/_l1*sp.cos(phi_s),-hc/_l1*sp.sin(phi_s)
    q=sp.numer(sp.together(sp.simplify((hc/_l0+Mx-hc/_l1)**2-Mx**2-px**2-py**2))); s_=sp.solve(sp.expand(q),_l1); assert len(s_)==1
    return sp.simplify(s_[0]-_l0)
_sM=_shift(_M,_lC*_m); assert not _sM.has(_l0)                            # h=λC m c。入射波長によらない
_sh=sp.lambdify(phi_s,_shift(_m,_lC*_m).subs(_lC,2.43))                     # 自由な電子（pm）
_L0,_2d=71.1,402.; _th=lambda k,L: np.degrees(np.arcsin(k*L/_2d)) if k*L<=_2d else np.inf
_t0=_th(1,_L0); _d2=np.degrees(_sh(np.pi/2)/_L0*np.tan(np.radians(_t0)))
_c={k:_th(k,_L0+_sh(np.pi/2))-_th(k,_L0) for k in range(1,50) if _th(k,_L0+_sh(np.pi/2))<=75}      # 使える次数の総当たり
_nb=max(_c,key=_c.get); assert sorted(_c)==[1,2,3,4,5]
_fp=lambda a: np.degrees(brentq(lambda f:_th(_nb,_L0+_sh(f))-a,1e-6,np.pi)); _ph=_fp(64.)
print('丸める前 (2)',_t0,_d2,' (3)',_c,' (4)',_ph,'  θ=63.95〜64.05° なら φ=',_fp(63.95),_fp(64.05))
check(__file__, [('1','Δθ',_dth),('2','θ_0',_r3(_t0)),('2','角度差',_r3(_d2)),('3','n',_nb),('3','角度差',_r3(_c[_nb])),('4','φ',_r3(_ph)),('5','(ii) 波長の変化',_sM)],
      vals=[{_Dl:.013,lam:1.7,th:.61,_m:1.3,_M:7.9,_lC:.37,phi_s:1.13},{_Dl:.02,lam:.9,th:1.21,_m:.4,_M:5.3,_lC:1.9,phi_s:2.3}])
_k=0
for _p,_tm,_dt in ((1.3,1.2,1e-4),(2.6,.8,3e-5)):                          # (5)(i) 近似しない角度差（θmax 以下で走査した最大）が δθ になる λ
    _T=np.linspace(.01,_tm,2001); _far=lambda L: np.max(np.arcsin(np.sin(_T)*(1+_sh(_p)/L))-_T)-_dt
    _lm=brentq(_far,2.43*2e2,2.43*1e7); assert _far(_lm*.9)>0>_far(_lm*1.1)   # 波長が短い側で分離できる
    assert _ok(_lm,2.43*(1-np.cos(_p))*np.tan(_tm)/_dt,2e-3),'5 波長の上限'; _k+=1
assert 3e-6<_sh(np.pi/2)/4e5<1e-5 and .02<_sh(np.pi/2)/_L0<.09           # 相対変化：可視光（400 nm）は 10⁻⁵ 程度、X線は数 %
assert _ok(12*1.6605e-27/9.109e-31,2e4,.1)                                # 炭素の M/m
print('PHY-PHO-016：記述の式',_k,'個と一致')

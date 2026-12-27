# T20083-1 isothermal gas column: exact pressure difference, rigid body oscillation, flexible balloon
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp

z, L, S, n, m, g, R, T, M, v, c0 = sp.symbols('z L S n m g R T M v c0', positive=True)
al = m*g/(R*T)
c = c0*sp.exp(-al*z)
# hydrostatic: dp/dz = -c m g with p = cRT
print('hydrostatic check', sp.simplify(sp.diff(c*R*T, z) + c*m*g))
c0sol = sp.solve(sp.Eq(S*sp.integrate(c, (z, 0, L)), n), c0)[0]
print('c(0) =', sp.simplify(c0sol), ' claim diff', sp.simplify(c0sol - n*al/(S*(1 - sp.exp(-al*L)))))
diff = sp.simplify((c.subs(z, 0) - c.subs(z, L)).subs(c0, c0sol))
print('c(0)-c(L) =', diff, ' claim nmg/(RTS) diff', sp.simplify(diff - n*m*g/(R*T*S)))
# equilibrium height
z0 = sp.log(m*v*c0/M)/al
print('z0 check', sp.simplify(c.subs(z, z0)*m*v - M))
# force near z0 : F = (c(z) m v - M) g ; derivative at z0
F = (c*m*v - M)*g
k_eff = sp.simplify(-sp.diff(F, z).subs(z, z0))
print('k_eff', k_eff, ' claim M g alpha diff', sp.simplify(k_eff - M*g*al))
vals = {m: 4.4e-2, g: 9.8, R: 8.3, T: 300}
alpha = float(al.subs(vals)); om = np.sqrt(9.8*alpha)
print('alpha', alpha, ' omega', om, ' period', 2*np.pi/om)
# numerical: nonlinear motion of rigid body in exponential atmosphere, small amplitude
Mv, vv, c0v = 1.0e-3, 1.0, 50.0  # kg, m^3, mol/m^3  -> rho0 = 2.2 kg/m^3
z0v = np.log(4.4e-2*vv*c0v/Mv)/alpha
f = lambda t, y: [y[1], (c0v*np.exp(-alpha*y[0])*4.4e-2*vv - Mv)*9.8/Mv]
s = solve_ivp(f, [0, 2000], [z0v + 1.0, 0], max_step=0.5, rtol=1e-10, atol=1e-10)
zz = s.y[0] - z0v
crossings = s.t[1:][(zz[:-1] < 0) & (zz[1:] >= 0)]
print('z0 [m]', z0v, ' simulated period', np.mean(np.diff(crossings)))
# flexible balloon: volume = n' R T / p(z); buoyancy = c(z) m g * volume = n' m g, independent of z
np_, p = sp.symbols("n' p", positive=True)
Vb = np_*R*T/(c*R*T)
print('balloon buoyancy', sp.simplify(c*m*g*Vb))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_cz=sp.Function('c')
_al=sp.simplify(-sp.solve(sp.Eq(R*T*_cz(z).diff(z),-m*g*_cz(z)),_cz(z).diff(z))[0]/_cz(z))      # 薄い層のつり合い dp=-cmg dz，p=cRT
_dp=sp.simplify(m*g*sp.integrate(c.subs(c0,c0sol),(z,0,L)))                                  # 層のつり合いを底から上端まで足す
_tau=2*sp.pi*sp.sqrt(M/k_eff); _w=2*np.pi/om
_A=sp.Symbol('alpha',positive=True)
_v=[{n:2.3,m:.044,g:9.8,R:8.3,T:310,S:.37,L:5200.,M:.031,v:.9,c0:2.7},{n:71.,m:.13,g:3.7,R:8.3,T:190,S:1.9,L:2900.,M:.4,v:1.3,c0:5.1}]
for _s in _v: _s[_A]=float(_al.subs(_s))
check(__file__, [('1','p(0)-p(L)',_dp), ('1','c(0)-c(L)',diff), ('2','α',_al), ('2','c(0)',c0sol), ('4','τ',_tau),
                 ('4','τの値',float(f'{_w:.1e}'))], vals=_v)          # 有効数字2桁に丸めて比べる
assert _ok(np.mean(np.diff(crossings)),_w,1e-3)        # 小さい振幅の数値積分の周期
# 記述欄の式
_dz,_mp,_Ms=sp.symbols('Delta_z m_p M_s',positive=True)
_z0=sp.solve(sp.Eq(c*m*v,M),z)[0]                      # 浮力＝重力
_F1=sp.diff(F,z).subs(z,_z0)*_dz                       # つり合いからのずれの1次
_Fb=c*m*g*Vb-(np_*_mp+_Ms)*g                           # 風船：浮力－重力
_v2=[{**_s,_dz:_a,_mp:_s[m]*_b,_Ms:_a/50,np_:_b*3} for _s,_a,_b in zip(_v,(.7,.3),(.3,.6))]
_tex=[('3 z0',_z0,sp.log(m*v*c0/M)/_A,_v2), ('4 合力',_F1,-M*g*_A*_dz,_v2),
      *[('5 合力',_Fb.subs(z,_h),(np_*(m-_mp)-_Ms)*g,_v2) for _h in (0,L/3,L)]]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert sp.simplify(sp.diff(_Fb,z))==0                  # 高さによらない → 復元力が無く、(3) のような静止位置は無い
# (3) 静止位置がある条件：力の符号を高さで走査した結果と、mvc(L)<M<mvc(0) を比べる
_rg=np.random.default_rng(0); _cnt=[0,0]
for _ in range(400):
    _al1,_c1,_L1,_mv,_M1=_rg.uniform(.1,2),_rg.uniform(.5,3),_rg.uniform(.3,3),_rg.uniform(.2,2),_rg.uniform(.01,4)
    _f=_c1*np.exp(-_al1*np.linspace(0,_L1,2001))*_mv-_M1; _has=bool(np.any(_f[:-1]*_f[1:]<0))
    assert _has==(_mv*_c1*np.exp(-_al1*_L1)<_M1<_mv*_c1), '3 条件'
    _cnt[_has]+=1
assert min(_cnt)>50
print('PHY-THD-019：記述欄の式',len(_tex),'個と一致')

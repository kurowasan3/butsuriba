# M37-1 verification: two masses, three springs; middle spring length chosen so omega_anti = 2 omega_same
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp

m, k, l, L, d, t = sp.symbols('m k l L d t', positive=True)
kc = k*l/L                     # spring constant inversely proportional to natural length (same material as outer)
K = sp.Matrix([[k + kc, -kc], [-kc, k + kc]])
ev = K.eigenvals()
print('eigen (k_eff):', ev)
w_same = sp.sqrt(k/m); w_anti = sp.sqrt((k + 2*kc)/m)
Lsol = sp.solve(sp.Eq(w_anti, 2*w_same), L)
print('(1) L =', Lsol, ' kc =', kc.subs(L, Lsol[0]))
w = w_same
xA = d/2*(sp.cos(w*t) + sp.cos(2*w*t)); xB = d/2*(sp.cos(w*t) - sp.cos(2*w*t))
kcv = kc.subs(L, Lsol[0])
# check equations of motion
eqA = sp.simplify(m*sp.diff(xA, t, 2) - (-k*xA - kcv*(xA - xB)))
eqB = sp.simplify(m*sp.diff(xB, t, 2) - (-k*xB - kcv*(xB - xA)))
print('(3) EOM residuals:', eqA, eqB, ' ICs:', xA.subs(t, 0), xB.subs(t, 0), sp.diff(xA, t).subs(t, 0), sp.diff(xB, t).subs(t, 0))
# (4) first time A at rest at x=0 : solve numerically over a fine grid
T1 = sp.pi*sp.sqrt(m/k)
print('(4) at t=pi sqrt(m/k): xA', sp.simplify(xA.subs(t, T1)), 'vA', sp.simplify(sp.diff(xA, t).subs(t, T1)),
      'xB', sp.simplify(xB.subs(t, T1)), 'vB', sp.simplify(sp.diff(xB, t).subs(t, T1)))
# middle-spring deformation and B max displacement
print('    xB - xA =', sp.simplify(sp.trigsimp(xB - xA)))
E0 = sp.Rational(1, 2)*k*d**2 + sp.Rational(1, 2)*kcv*d**2
print('(2) initial energy (work) =', sp.simplify(E0))

# numeric : check that no earlier instant has xA=0 and vA=0 simultaneously
mv, kv, dv = 1.0, 4.0, 0.1
kcv_ = 1.5*kv
rhs = lambda tt, y: [y[2], y[3], (-kv*y[0] - kcv_*(y[0]-y[1]))/mv, (-kv*y[1] - kcv_*(y[1]-y[0]))/mv]
ts = np.linspace(0, np.pi*np.sqrt(mv/kv)*1.0001, 200001)
s = solve_ivp(rhs, [0, ts[-1]], [dv, 0, 0, 0], t_eval=ts, rtol=1e-12, atol=1e-14)
score = np.abs(s.y[0])/dv + np.abs(s.y[2])/(dv*np.sqrt(kv/mv))
i = np.argmin(score[1000:]) + 1000
print('numeric: best (xA=0,vA=0) at t=%.6f (pi*sqrt(m/k)=%.6f) score %.2e; xB=%.6f vB=%.2e' % (ts[i], np.pi*np.sqrt(mv/kv), score[i], s.y[1][i], s.y[3][i]))
# list all near-zero vA instants with |xA| small before T1
cand = [(ts[j], s.y[0][j]) for j in range(1, len(ts)-1) if np.sign(s.y[2][j]) != np.sign(s.y[2][j+1])]
print('vA=0 instants (t, xA):', [(round(a, 5), round(b, 5)) for a, b in cand])
print('max xB before T1:', s.y[1].max(), ' (9d/16 =', 9*dv/16, ')')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{m:.83,k:3.7,l:1.3,d:.21,t:.67}, {m:1.9,k:11.0,l:.45,d:.083,t:1.9}]
_lam=lambda vec:sp.simplify((K*sp.Matrix(vec))[0]/vec[0])    # 復元力の行列 K に同じ向き・逆向きの変位を入れる
_L=sp.solve(sp.Eq(_lam([1,-1]),4*_lam([1,1])),L)[0]; _kc=kc.subs(L,_L)
_w1,_w2=[sp.sqrt(_lam(_q).subs(L,_L)/m) for _q in ([1,1],[1,-1])]
_q=sp.symbols('_q',real=True); _W=sp.integrate((k+_kc)*_q,(_q,0,d))              # B を固定：S1 と S2 の力に逆らう仕事
_xA=d/2*sp.cos(_w1*t)+d/2*sp.cos(_w2*t); _xB=d/2*sp.cos(_w1*t)-d/2*sp.cos(_w2*t)  # 初期条件 (d,0) を2つの振動に分ける
_h=sp.symbols('_h',positive=True); _sc=lambda f:sp.simplify(sp.simplify(f.subs(t,_h/_w1))/d)      # θ=ω1 t の関数
_C=sp.symbols('_C',real=True); _pa=sp.expand(sp.expand_trig(_sc(_xA))).subs(sp.cos(_h),_C); _pb=sp.expand(sp.expand_trig(_sc(_xB))).subs(sp.cos(_h),_C)
_c4=[_r for _r in sp.solve(_pa,_C) if sp.simplify((1-_r**2)*sp.diff(_pa,_C)**2)==0]               # x_A=0 かつ v_A=0 となる cosθ
assert len(_c4)==1
_t4=sp.acos(_c4[0])/_w1; _m5=max(_pb.subs(_C,_r) for _r in sp.solve(sp.diff(_pb,_C),_C)+[1,-1])*d
check(__file__, [('1','L',_L), ('2','仕事',_W), ('3','x_A',_xA), ('3','x_B',_xB), ('4','x_B',_xB.subs(t,_t4)), ('4','B の速度',sp.diff(_xB,t).subs(t,_t4)), ('5','x_B',_m5)], vals=_vals)
_tex=[('4 時刻',_t4,sp.pi*sp.sqrt(m/k))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_n={m:mv,k:kv,d:dv}                                          # 数値積分（刻み ts の分だけずれる）
assert score[i]<1e-6 and _ok(ts[i],_t4.subs(_n),2e-5) and _ok(s.y[1][i],-dv) and abs(s.y[3][i])<1e-6 and _ok(s.y[1].max(),_m5.subs(_n))
_fA,_fB=[sp.lambdify(t,_f.subs(_n))(ts) for _f in (_xA,_xB)]; assert np.abs(s.y[0]-_fA).max()<1e-9 and np.abs(s.y[1]-_fB).max()<1e-9

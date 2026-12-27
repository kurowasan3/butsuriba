# P24-1 verification: plate A on vertical spring, block B on it; separation, reunion, inelastic collision
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

M, m, k, g, D, u, y = sp.symbols('M m k g D u y', positive=True)
d0 = (M + m)*g/k
# (2) energy: (1/2)(M+m)u^2 = (1/2)k D^2 - (M+m) g D   (spring natural length at y=0)
u2 = sp.solve(sp.Eq((M+m)*u**2/2, k*D**2/2 - (M+m)*g*D), u**2)[0]
print('u^2 =', sp.factor(u2))
# (4) u = pi g sqrt(M/k)
Dsol = sp.solve(sp.Eq(u2, sp.pi**2*g**2*M/k), D)
print('D solutions:', [sp.simplify(s) for s in Dsol])
Dexp = (M+m)*g/k*(1 + sp.sqrt(1 + sp.pi**2*M/(M+m)))
print('check D:', [sp.simplify(s - Dexp) for s in Dsol])
# arctan z < z  -> A returns first
z = sp.symbols('z', positive=True)
print('t_A = (2/w) atan(w u/g), t_B = 2u/g ; z - atan z derivative =', sp.simplify(sp.diff(z - sp.atan(z), z)))
# (5) collision
Vp = sp.simplify((M*u - m*u)/(M+m))
H = sp.simplify(Vp**2/(2*g)).subs(u, sp.pi*g*sp.sqrt(M/k))
print('H =', sp.factor(H))
heat = sp.simplify(M*u**2/2 + m*u**2/2 - (M+m)*Vp**2/2)
print('heat =', sp.factor(heat))

# ---------- numerical simulation with contact ----------
def simulate(Mv=2.0, mv=1.0, kv=50.0, gv=9.8, e_inelastic=True, tmax=6.0):
    Dv = float(Dexp.subs({M: Mv, m: mv, k: kv, g: gv}))
    w = np.sqrt(kv/Mv)
    # phase 1: together from y=-D at rest
    def rhs_tog(t, s): return [s[1], (-kv*s[0])/(Mv+mv) - gv]
    def contact_zero(t, s):  # contact force on B: N = m(g + a) where a = -k y/(M+m) - g -> N = -m k y/(M+m) -> zero at y=0
        return s[0]
    contact_zero.terminal = True; contact_zero.direction = 1
    s1 = solve_ivp(rhs_tog, [0, tmax], [-Dv, 0], events=contact_zero, rtol=1e-12, atol=1e-12)
    t_sep = s1.t_events[0][0]; useps = s1.y_events[0][0][1]
    print(f'separation at t={t_sep:.6f}, y={s1.y_events[0][0][0]:.2e}, u={useps:.6f}, expected u={np.pi*gv/w:.6f}')
    # phase 2: separate
    def rhs_sep(t, s):
        yA, vA, yB, vB = s
        return [vA, -kv*yA/Mv - gv, vB, -gv]
    def meet(t, s): return s[2] - s[0]
    meet.terminal = True; meet.direction = -1
    s2 = solve_ivp(rhs_sep, [t_sep, t_sep + tmax], [0, useps, 0, useps], events=meet, rtol=1e-12, atol=1e-12,
                   first_step=1e-6, max_step=1e-3)
    # skip trivial event at start: check time
    tm = s2.t_events[0]; ym = s2.y_events[0]
    idx = [i for i, tt in enumerate(tm) if tt - t_sep > 1e-4][0]
    tmeet = tm[idx]; st = ym[idx]
    print(f'meet after {tmeet - t_sep:.6f} (T_A={2*np.pi/w:.6f}) at yA={st[0]:.2e}, vA={st[1]:.5f}, vB={st[3]:.5f}')
    # check B always above A before meeting
    s2b = solve_ivp(rhs_sep, [t_sep, tmeet], [0, useps, 0, useps], rtol=1e-12, atol=1e-12, max_step=1e-3, dense_output=True)
    gap = s2b.y[2] - s2b.y[0]
    print('min gap before meeting (should be >=0):', gap[1:-1].min())
    # A returns to y=0 time (first downward crossing)
    ret = [s2b.t[i] for i in range(1, len(s2b.t)) if s2b.y[0][i-1] > 0 >= s2b.y[0][i]]
    print('A first returns at', ret[0] - t_sep, ' formula', 2/w*np.arctan(w*useps/gv), '; B returns at', 2*useps/gv)
    # phase 3: inelastic
    V = (Mv*st[1] + mv*st[3])/(Mv+mv)
    # continue together? contact force N = -m k y/(M+m) ... with y=0 and V>0 they separate immediately
    Hmax = V**2/(2*gv)
    print(f'V after collision {V:.6f}, B max height {Hmax:.6f}, formula {float(H.subs({M:Mv,m:mv,k:kv,g:gv})):.6f}')
    heatn = 0.5*Mv*st[1]**2 + 0.5*mv*st[3]**2 - 0.5*(Mv+mv)*V**2
    print('heat', heatn, 'formula', float(heat.subs({M:Mv,m:mv,k:kv,g:gv,u:useps})))
simulate()
simulate(Mv=3.0, mv=0.5, kv=80.0)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{M:1.7,m:.6,k:43.0,g:9.8,D:1.31}, {M:.8,m:1.3,k:67.0,g:9.8,D:.94}]
_y,_a,_t=sp.symbols('_y _a _t',real=True)
_ac=-k*_y/(M+m)-g; _ys=sp.solve(m*(_ac+g),_y)[0]             # 一体の加速度。B が受ける垂直抗力 m(a+g)=0 の位置
_u2=2*sp.integrate(_ac,(_y,-D,_ys)); _Dm=[_z for _z in sp.solve(_u2,D) if _z!=0][0]
_yA=sp.Function('_yA'); _wA=sp.sqrt(k/M)
_sA=sp.dsolve(sp.Eq(M*_yA(_t).diff(_t,2),-k*_yA(_t)-M*g),ics={_yA(0):0,_yA(_t).diff(_t).subs(_t,0):u}).rhs      # 離れた後の A
_TA=2*sp.pi/_wA; assert sp.simplify(_sA.subs(_t,_TA))==0 and sp.simplify(sp.diff(_sA,_t).subs(_t,_TA)-u)==0        # 初めて上向きに y=0 を通る時刻
_u4=sp.solve(sp.Eq(2*u/g,_TA),u)[0]                          # B が落ちて戻る時間と等しい
_D4=[_z for _z in sp.solve(sp.Eq(_u2,_u4**2),D) if _z.subs(_vals[0])>0][0]
_V=sp.solve(sp.Eq(M*_u4-m*_u4,(M+m)*_a),_a)[0]               # A は上向き u、B は下向き u
_H=_V**2/(2*g); _Q=(M+m)*_u4**2/2-(M+m)*_V**2/2
check(__file__, [('1','B が離れる位置の y',_ys), ('2','u',sp.sqrt(_u2)), ('4','u',_u4), ('4','D',_D4), ('5','最高点の y',_H)], vals=_vals)
_tex=[('1 D の下限',_Dm,2*(M+m)*g/k), ('5 失われたエネルギー',_Q,2*sp.pi**2*M**2*m*g**2/(k*(M+m)))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    _tA=(2/_wA*sp.atan(_wA*u/g)).subs(u,sp.sqrt(_u2)); _tB=2*sp.sqrt(_u2)/g        # (3) A, B が y=0 に戻る時刻
    assert (D-_Dm).subs(_s)>0 and _ok(_sA.subs(_t,_tA).subs(u,sp.sqrt(_u2)).subs(_s),0) and _tA.subs(_s)<_tB.subs(_s) and _D4.subs(_s)>_Dm.subs(_s)
    # 数値積分：D=_D4 で放し、離れてから再び出会うまで
    _Mn,_mn,_kn,_gn=[_s[_q] for _q in (M,m,k,g)]
    _e1=lambda t,y:y[0]; _e1.terminal=True; _e1.direction=1
    _r1=solve_ivp(lambda t,y:[y[1],-_kn*y[0]/(_Mn+_mn)-_gn],[0,9],[-float(_D4.subs(_s)),0],events=_e1,rtol=1e-12,atol=1e-13)
    _un=_r1.y[1,-1]; assert _ok(_un,_u4.subs(_s))
    _f=lambda t,y:[y[1],-_kn*y[0]/_Mn-_gn,y[3],-_gn]; _tm=float(_TA.subs(_s))
    _e2=lambda t,y:y[0]; _e2.direction=-1
    _r2=solve_ivp(_f,[0,_tm],[0,_un,0,_un],events=_e2,rtol=1e-12,atol=1e-13,dense_output=True)
    _yy=_r2.y[:,-1]; assert abs(_yy[0])<1e-8 and abs(_yy[2])<1e-8 and _ok(_yy[1],_un) and _ok(_yy[3],-_un)     # y=0 で出会う
    _gp=_r2.sol(np.linspace(.01*_tm,.99*_tm,2000)); assert (_gp[2]-_gp[0]).min()>0                             # それまで B は A より上
    assert _ok([_z for _z in _r2.t_events[0] if _z>1e-3][0],_tA.subs(D,_D4).subs(_s))
    _Vn=(_Mn*_yy[1]+_mn*_yy[3])/(_Mn+_mn); assert _ok(_Vn**2/2/_gn,_H.subs(_s))
    assert _ok(_Mn*_yy[1]**2/2+_mn*_yy[3]**2/2-(_Mn+_mn)*_Vn**2/2,_Q.subs(_s))

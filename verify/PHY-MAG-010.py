# T20001-1 verification: charged particle in a rotating smooth tube in uniform B
import sympy as sp
import numpy as np
from scipy.integrate import solve_ivp

m, q, B, w, r0, t = sp.symbols('m q B omega r0 t', positive=True)
wc = q*B/m
r = sp.Function('r')
# Tube rotates CLOCKWISE seen from above (theta_dot = -w), B along +z.
# Lab-frame polar eqs: m(r'' - r th'^2) = F_r ; m(r th'' + 2 r' th') = F_th
th_d = -w
v_r, v_th = sp.symbols('v_r v_th')
# Lorentz force q v x B, v = v_r rhat + v_th phihat ; rhat x zhat = -phihat ; phihat x zhat = rhat
F_r_L = q*v_th*B
F_th_L = -q*v_r*B
rr = sp.symbols('rr'); rd = sp.symbols('rd')
Fr = F_r_L.subs(v_th, rr*th_d)
radial = sp.simplify((Fr)/m + rr*th_d**2)   # r'' = ...
print('r_ddot =', sp.factor(radial))
Om2 = sp.factor(-radial/rr)
print('Omega^2 =', Om2, ' == w(wc-w)?', sp.simplify(Om2 - w*(wc-w)) == 0)
# tube normal force N (tangential): m*2*rd*th_d = F_th_L + N
N = sp.simplify(m*2*rd*th_d - F_th_L.subs(v_r, rd))
print('N =', sp.factor(N), ' == m(wc-2w) rd ?', sp.simplify(N - m*(wc-2*w)*rd) == 0)
# max of Omega
wmax = sp.solve(sp.diff(w*(wc-w), w), w)
print('omega at max Omega:', wmax, ' Omega_max =', sp.simplify(sp.sqrt((w*(wc-w)).subs(w, wmax[0]))))
# motor work from r0 (released at rest relative to tube) to r=0: dKE lab
Om = sp.sqrt(w*(wc-w))
KE0 = sp.Rational(1,2)*m*(w*r0)**2
KE1 = sp.Rational(1,2)*m*(Om*r0)**2
W = sp.factor(sp.simplify(KE1-KE0))
print('W(r0->0) =', W)
# check power integral: P = N * (r*w) * sign ; tube velocity at particle = -w r phihat; power of N = N*(-w r)
rt = r0*sp.cos(Om*t)
rdt = sp.diff(rt, t)
Nt = m*(wc-2*w)*rdt
P = Nt*(-w*rt)
Wint = sp.simplify(sp.integrate(P, (t, 0, sp.pi/(2*Om))))
print('W by integrating power =', sp.factor(Wint), ' match:', sp.simplify(Wint-W) == 0)

# numeric: free particle in B with initial velocity of tube point, omega = wc/2 -> stays on tube line
mv, qv, Bv, r0v = 1.0, 1.0, 2.0, 1.0
wcv = qv*Bv/mv
for wv in [wcv/2, 0.3*wcv]:
    def f(tt, y):
        x, yy, vx, vy = y
        ax = qv/mv*(vy*Bv); ay = qv/mv*(-vx*Bv)
        return [vx, vy, ax, ay]
    # start at (r0,0), velocity of tube point (clockwise): (0, -w r0)
    sol = solve_ivp(f, [0, 2*np.pi/wcv], [r0v, 0, 0, -wv*r0v], rtol=1e-10, atol=1e-12, dense_output=True)
    ts = np.linspace(0, 2*np.pi/wcv, 400)
    X, Y = sol.sol(ts)[0], sol.sol(ts)[1]
    # angle of tube = -w t ; perpendicular distance from tube line
    dperp = -X*np.sin(-wv*ts) + Y*np.cos(-wv*ts)
    print(f'w={wv/wcv:.2f} wc: max distance of free particle from tube line =', np.max(np.abs(dperp)))
    if abs(wv - wcv/2) < 1e-12:
        # circle of diameter r0 through C : center (r0/2,0)? check |pos - c| const
        R = np.hypot(X - X.mean(), Y - Y.mean())
        print('  circle radius spread', R.min(), R.max(), ' center', X.mean(), Y.mean())
        print('  lab speed spread', np.ptp(np.hypot(sol.sol(ts)[2], sol.sol(ts)[3])))

# numeric: constrained motion r'' = -Omega^2 r with confinement, check period
wv = 0.3*wcv
Omv = np.sqrt(wv*(wcv-wv))
sol = solve_ivp(lambda tt, y: [y[1], -qv*Bv*wv/mv*y[0] + wv**2*y[0]], [0, 2*np.pi/Omv], [r0v, 0], rtol=1e-11, atol=1e-12)
print('after one predicted period r =', sol.y[0, -1], ' rdot =', sol.y[1, -1])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_wc=sp.symbols('omega_c',positive=True); _c=lambda z: sp.simplify(sp.sympify(z).subs(B,_wc*m/q))
_O2=_c(Om2); _O=sp.sqrt(_O2); _rd=sp.diff(r0*sp.cos(_O*t),t)
_wm=sp.solve(sp.diff(_O2,w),w); assert len(_wm)==1
_W=(m*_O2*r0**2-m*(w*r0)**2)/2           # 運動エネルギーの変化（C を通る速さは r0Ω）
_vals=[{m:1.3,r0:.7,w:.62,_wc:1.9,t:.83}, {m:.4,r0:2.1,w:2.3,_wc:2.9,t:1.7}]
check(__file__, [('1','T',2*sp.pi/_O), ('2','ω',_wm[0]), ('2','T_min',(2*sp.pi/_O).subs(w,_wm[0])), ('3','N',sp.Abs(_c(N).subs(rd,_rd))), ('5','W',_W)], vals=_vals)
# (1) 回転の向きと ω の走査：ローレンツ力は外積で求め、管に沿った運動を積分する（ω_c=1、r0=1）
def _along(th,T):                        # th：反時計回りを正とする角速度
    f=lambda tt,y: [y[1], np.cross([y[1],y[0]*th,0],[0,0,1])[0]+y[0]*th**2]      # 成分は（管に沿う, 反時計回り, 上）
    return solve_ivp(f,[0,T],[1,0],rtol=1e-9,atol=1e-11,max_step=.2).y[0]
for _d in (1,-1):
    for _o in (.03,.1,.3,.5,.7,.9,.97,1.,1.03,1.2,2.):
        _y=_along(_d*_o,45); assert (_y.min()<-.99 and np.abs(_y).max()<1+1e-6)==(_d==-1 and _o<1), (_d,_o)
_os=np.linspace(.001,.999,999); assert abs(_os[np.argmin([float((2*sp.pi/_O).subs({w:k,_wc:1})) for k in _os])]-.5)<1e-9
assert all((float(_W.subs({w:k,_wc:1,m:1,r0:1}))<0)==(k>.5) for k in _os if abs(k-.5)>1e-9)      # (5) W<0 は ω_c/2<ω<ω_c
# (3)(5) 地面から見た運動方程式を、硬いばねで管の線上に保って積分し、管の力と仕事を比べる
for _s in _vals:
    _M,_R,_o,_g,_t1=[_s[k] for k in (m,r0,w,_wc,t)]; _On=float(_O.subs(_s)); _k=_M*(1500*_g)**2; _cc=_M*1500*_g
    def _tube(tt,y):                     # 管の力（時計回りの接線の向きが正）
        n=np.array([-np.sin(_o*tt),-np.cos(_o*tt)]); a_=np.array([np.cos(_o*tt),-np.sin(_o*tt)])
        return -_k*(y[:2]@n)-_cc*(y[2:4]@n-_o*(y[:2]@a_)), n, y[:2]@a_
    def _f(tt,y):
        F_,n,_=_tube(tt,y); L_=_M*_g*np.cross([y[2],y[3],0],[0,0,1])[:2]
        return [y[2],y[3],*((L_+F_*n)/_M),F_*(y[2:4]@n)]       # 最後は管の力の仕事
    _ev=lambda tt,y: _tube(tt,y)[2]
    _ev.terminal=True; _ev.direction=-1
    _S=solve_ivp(_f,[0,3/_On],[_R,0,0,-_o*_R,0],method='LSODA',events=_ev,rtol=1e-9,atol=1e-11,dense_output=True)
    assert _ok(_S.t[-1],np.pi/2/_On,2e-3) and _ok(_S.y[4,-1],_W.subs(_s),3e-3)
    _tn=.6*_S.t[-1]; assert _ok(abs(_tube(_tn,_S.sol(_tn))[0]),sp.Abs(_c(N).subs(rd,_rd)).subs({**_s,t:_tn}),3e-3)
# (4) ω=ω_c/2：管なしの自由な運動が、いつも管の線上にある。C と出発点を直径の両端とする円、速さ一定
_rows=[]
for _s in _vals:
    _g,_R=_s[_wc],_s[r0]; _S=solve_ivp(lambda tt,y: [y[2],y[3],*(_g*np.cross([y[2],y[3],0],[0,0,1]))[:2]],[0,2*np.pi/_g],[_R,0,0,-_g/2*_R],rtol=1e-11,atol=1e-13,max_step=.02/_g)
    _x,_y,_p=_S.y[0],_S.y[1],_g/2*_S.t; assert np.abs(_x*np.sin(_p)+_y*np.cos(_p)).max()<1e-8
    _dia=max(np.hypot(_x-_R,_y)); _sp=np.hypot(_S.y[2],_S.y[3]); assert np.ptp(_sp)<1e-8 and np.hypot(_x,_y).min()<.02*_R
    _cx,_cy=(_x.max()+_x.min())/2,(_y.max()+_y.min())/2; _ra=np.hypot(_x-_cx,_y-_cy); assert np.ptp(_ra)<1e-3*_R and abs(_cx-_R/2)<1e-3*_R and abs(_cy)<1e-3*_R
    _rows.append((_s,{'半径':_dia/2,'速さ':_sp.mean()}))
_tex=[('4 半径','半径',r0/2), ('4 速さ','速さ',_wc*r0/2)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s,_h in _rows: assert _ok(_f.subs(_s),_h[_c],1e-4), _n
print('PHY-MAG-010：記述欄の式',len(_tex),'個と一致')

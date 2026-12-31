# PHY-OSC-083 : 回転する管の中の小球（床の系の2次元運動を拘束力つきで数値積分して確かめる）
import numpy as np, sympy as sp, sys, pathlib
from scipy.integrate import solve_ivp
m, w, r0, u, r, t = sp.symbols('m omega r_0 u r t', positive=True)
def run(mv, wv, r0v, uv, tmax, dense=False):
    # 床の系：位置 (x,y)。管の向き e=(cos wt, sin wt)。管に沿う成分の運動方程式は r''=w^2 r（回転系）
    # ここでは床の系で、拘束力 N（管に垂直）を角運動量から決めず、極座標の式 r''-r w^2=0 を使わずに
    # x,y の運動方程式  m a = N n  （n は管に垂直）を、拘束 (−sin, cos)·(x,y)=0 を保つ N で解く
    def f(tt, s):
        x, y, vx, vy = s
        th = wv*tt
        n = np.array([-np.sin(th), np.cos(th)]); e = np.array([np.cos(th), np.sin(th)])
        # 拘束 g = n·X = 0 の2階微分 = 0 から N を決める
        X = np.array([x, y]); V = np.array([vx, vy])
        dn = -wv*e; ddn = -wv**2*n
        # d2/dt2 (n·X) = ddn·X + 2 dn·V + n·A = 0,  A = (N/m) n
        N = -mv*(ddn @ X + 2*dn @ V)
        A = N/mv*n
        return [vx, vy, A[0], A[1]]
    s0 = [r0v, 0, -uv, wv*r0v]
    return solve_ivp(f, [0, tmax], s0, rtol=1e-11, atol=1e-13, dense_output=True, max_step=0.01)
mv, wv, r0v = 0.3, 2.0, 0.5
# (1) u<w r0：最小距離
uv = 0.6
sol = run(mv, wv, r0v, uv, 3)
ts = np.linspace(0, 3, 30001); R = np.hypot(*sol.sol(ts)[:2])
assert abs(R.min() - np.sqrt(r0v**2 - uv**2/wv**2)) < 1e-6
# (2) u>w r0：O 通過時の管に対する速さ（床の速さ＝管に沿う成分のみ）
uv = 1.5
sol = run(mv, wv, r0v, uv, 2)
ts = np.linspace(0, 2, 200001); xs = sol.sol(ts)
i = np.argmin(np.hypot(xs[0], xs[1])); sp0 = np.hypot(xs[2][i], xs[3][i])
assert abs(sp0 - np.sqrt(uv**2 - wv**2*r0v**2)) < 1e-4
# (3)〜(5) u = w r0
uv = wv*r0v
sol = run(mv, wv, r0v, uv, 6)
t1 = np.log(2)/wv
assert abs(np.hypot(*sol.sol(t1)[:2]) - r0v/2) < 1e-7
K0 = 0.5*mv*(uv**2 + (wv*r0v)**2); ts = np.linspace(0, 6, 400001); xs = sol.sol(ts)
rend = np.hypot(*xs[:2, -1])
Kend = 0.5*mv*(xs[2][-1]**2 + xs[3][-1]**2)
assert abs((Kend - K0) - (-mv*wv**2*(r0v**2 - rend**2))) < 1e-8 and rend < 1e-5   # t→∞ で W → −m w^2 r0^2
# 角と道のり
X = xs[:2]; V = xs[2:]
cosang = (X*V).sum(0)/np.hypot(*X)/np.hypot(*V)
assert np.allclose(np.degrees(np.arccos(cosang[:260000:1000])), 135, atol=1e-5)
spd = np.hypot(*V); s_len = np.trapezoid(spd, ts)
assert abs(s_len - np.sqrt(2)*(r0v - rend)) < 1e-6
# 側壁の力 N = 2 m w^2 r：t=1 で
th = wv*1.0; e = np.array([np.cos(th), np.sin(th)]); n = np.array([-np.sin(th), np.cos(th)])
Xv = sol.sol(1.0)[:2]; Vv = sol.sol(1.0)[2:]
Nn = -mv*((-wv**2*n) @ Xv + 2*(-wv*e) @ Vv)
assert abs(abs(Nn) - 2*mv*wv**2*np.hypot(*Xv)) < 1e-7
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 0.3, w: 2.0, r0: 0.5, u: 0.6, r: 0.2}, {m: 1.1, w: 0.7, r0: 1.3, u: 0.4, r: 0.9}]
items = [('1', 'r_min', sp.sqrt(r0**2 - u**2/w**2)), ('2', 'w_0', sp.sqrt(u**2 - w**2*r0**2)),
         ('3', 't_1', sp.log(2)/w), ('3', 'N', 2*m*w**2*r), ('4', 'W', -m*w**2*r0**2),
         ('5', 'ψ', 135), ('5', 's', sp.sqrt(2)*r0)]
# (1) は u<ω r0、(2) は u>ω r0 の値の組で比べる（平方根の中が正になる側）
check(__file__, [it for it in items if it[0] != '2'], vals=vals, skip={('2', 'w_0'): 'u>ω r0 の値の組で下で比べる'})
vals2 = [{m: 0.3, w: 2.0, r0: 0.5, u: 1.5, r: 0.2}, {m: 1.1, w: 0.7, r0: 1.3, u: 2.4, r: 0.9}]
check(__file__, [it for it in items if it[0] == '2'], vals=vals2,
      skip={(a, b): 'u<ω r0 の値の組で上で比べた' for a, b, _ in items if a != '2'})

# PHY-GRV-026：亜鈴形衛星の潮汐力・張力・振動
# (2) は厳密な万有引力で張力を出して d の1次の係数をとる．(3)(4) は慣性系で剛体の亜鈴（重心は円軌道）を厳密な引力で数値積分して求める
import sys, pathlib, math
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
G, M, r0, m, d = sp.symbols('G M r_0 m d', positive=True)
Om = sp.sqrt(G*M/r0**3)
def lin(e): return sp.series(e, d, 0, 2).removeO()
T1 = lin(m*Om**2*(r0+d) - G*M*m/(r0+d)**2)                         # 動径：外側の小球の向心力の不足分
rr = sp.sqrt(r0**2+d**2)
T2 = lin(m*Om**2*d - G*M*m/rr**3*d)                                 # 進行方向：棒方向の成分
T3 = lin(-G*M*m/rr**3*d)                                            # 軌道面に垂直：軌道面へ向かう引力（遠心力なし）
assert sp.simplify(T1 - 3*m*Om**2*d) == 0
def run(psi0, dpsi0, tend, GM=1.0, R0=1.0, dd=1e-4):
    W = math.sqrt(GM/R0**3)
    def f(t, y):
        psi, w = y
        C = R0*np.array([math.cos(W*t), math.sin(W*t)]); u = np.array([math.cos(psi), math.sin(psi)])
        tau = 0.0
        for s in (1, -1):
            p = C + s*dd*u; F = -GM*p/np.linalg.norm(p)**3
            tau += (s*dd*u[0])*F[1] - (s*dd*u[1])*F[0]
        return [w, tau/(2*dd*dd)]
    return solve_ivp(f, (0, tend), [psi0, dpsi0], rtol=1e-11, atol=1e-13, dense_output=True, max_step=0.02)
T0 = 2*math.pi
s = run(0.01, 1.0, 4*T0)                       # 小さな振れ：θ=ψ-Ωt
tt = np.linspace(0, 4*T0, 40001); th = s.sol(tt)[0] - tt
z = [tt[i] - th[i]*(tt[i+1]-tt[i])/(th[i+1]-th[i]) for i in range(len(tt)-1) if th[i] < 0 <= th[i+1]]
Tlib = (z[-1]-z[0])/(len(z)-1)
s = run(0.0, 0.0, 3*T0)                        # 恒星に対して回っていない
th = s.sol(tt[:30001])[0] - tt[:30001]; cosm = math.cos(np.max(np.abs(th)))
s = run(math.pi/2+1e-3, 1.0, 3*T0)             # 90° から少しずらす：離れていく
th = s.sol(tt[:30001])[0] - tt[:30001]; assert np.max(np.abs(th - math.pi/2)) > 0.5
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{G: 1.3, M: 2.1, r0: 3.0, m: 0.7, d: 0.4, 'T_0': 5.0}, {G: 0.6, M: 5.0, r0: 1.9, m: 2.2, d: 0.3, 'T_0': 2.0}]
for v in vals: v['Omega'] = math.sqrt(v[G]*v[M]/v[r0]**3)
check(__file__, [('2', 'T_1', T1), ('2', 'T_2', T2), ('2', 'T_3', T3),
                 ('3', '周期', lambda v: v['T_0']*Tlib/T0), ('4', 'cosθ_m', cosm)], vals=vals, tol=1e-3)

# ばねピストン：6方向モデルの力 F=(nμ/3x)(u-V)^2（u は内部エネルギーから）で運動を数値積分し，
# 小振動の角振動数・振幅の減衰時間・止まった後の位置と温度を求めて照合
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
def run(Mv, nv, muv, kv, Rv, T0v, v0, tmax):
    X0 = np.sqrt(nv*Rv*T0v/kv)
    def f(t, y):
        x, V, U = y
        u = np.sqrt(2*U/(nv*muv))
        F = nv*muv/(3*x)*(u - V)**2
        return [V, (F - kv*x)/Mv, -F*V]
    sol = solve_ivp(f, (0, tmax), [X0, v0, 1.5*nv*Rv*T0v], rtol=1e-10, atol=1e-12, dense_output=True, max_step=0.02)
    return sol, X0
P = dict(Mv=200.0, nv=1.0, muv=1.0, kv=1.0, Rv=1.0, T0v=1.0)
# 小振動：周期と減衰時間
sol, X0 = run(**P, v0=0.01, tmax=1000)
t = np.linspace(0, 1000, 400001); x = sol.sol(t)[0] - X0; Vt = sol.sol(t)[1]
zc = t[1:][(Vt[:-1] < 0) & (Vt[1:] >= 0)]; w_num = 2*np.pi/np.mean(np.diff(zc))
pk = [np.max(np.abs(Vt[(t > a) & (t < a + 60)])) for a in (0, 900)]   # 速さの振幅で減衰を見る
tau_num = 900/np.log(pk[0]/pk[1])
print('omega', w_num, np.sqrt(8/3/200), ' tau', tau_num, 200*np.sqrt(3))
assert abs(w_num/np.sqrt(8/3/200) - 1) < 2e-3 and abs(tau_num/(200*np.sqrt(3)) - 1) < 0.03
# 大きなたたき：十分時間後
v0 = 0.5
sol, X0 = run(**P, v0=v0, tmax=6000)
xf, Vf, Uf = sol.y[:, -1]
Tf = Uf/1.5
print('Xf', xf, np.sqrt(X0**2 + 200*v0**2/4), ' Tf', Tf, 1 + 200*v0**2/4, ' Vf', Vf)
assert abs(Tf/(1 + 200*v0**2/4) - 1) < 2e-3 and abs(xf/np.sqrt(X0**2 + 200*v0**2/4) - 1) < 2e-3
M, n, mu, k, R, T0, V, u, X0s, v0s = sp.symbols('M n mu k R T_0 V u X_0 v_0', positive=True)
fac = sp.series((u - V)**2/u**2, V, 0, 2).removeO()
b = 2*k*X0s/u
tau = sp.simplify((2*M/b).subs({u: sp.sqrt(3*R*T0/mu), X0s: sp.sqrt(n*R*T0/k)}))
w0 = sp.sqrt(8*k/(3*M))
Xf = sp.sqrt(X0s**2 + M*v0s**2/(4*k)); Tfs = T0 + M*v0s**2/(4*n*R)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{M: 3.1, n: 1.3, mu: 0.4, k: 2.2, R: 1.7, T0: 2.5, V: 0.3, u: 1.9, X0s: 1.4, v0s: 0.8}, {M: 1.2, n: 0.6, mu: 1.5, k: 0.7, R: 2.9, T0: 0.9, V: 0.1, u: 3.3, X0s: 0.5, v0s: 2.0}]
check(__file__, [('1', '倍率', fac), ('2', 'X_0', sp.sqrt(n*R*T0/k)), ('2', 'ω_0', w0), ('3', 'b', b), ('3', 'τ', tau),
                 ('3', 'ω_0 τ', sp.simplify(w0*tau)), ('4', 'X_f', Xf), ('4', 'T_f', Tfs), ('5', '比', [3, 1])], vals=vals)

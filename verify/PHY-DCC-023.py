# PHY-DCC-023 検算：回路の微分方程式を数値積分し，振動数・定常振幅・電力の変化を平均の公式とは別に求める
import sys, pathlib
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

V0, I0, g, a = 0.30, 5.0e-3, 5.0e-2, 0.10
IN = lambda V: I0 - g*(V - V0)*(1 - (V - V0)**2/(3*a**2))
# (1) 極値を数値で
Vs = np.linspace(0.10, 0.50, 400001); Is = IN(Vs)
k1 = np.argmax(Is[:200000]); k2 = 200000 + np.argmin(Is[200000:])
Vmax, Imax, Vmin, Imin = Vs[k1], Is[k1]*1e3, Vs[k2], Is[k2]*1e3
# 回路：状態 (v, iL) ; T での電流の分かれ方 IN(V0-v) = iL + C dv/dt + v/R ; L diL/dt = v
L, C = 0.25e-6, 10e-9
def run(R, T):
    f = lambda t, y: [(IN(V0 - y[0]) - y[1] - y[0]/R)/C, y[0]/L]
    return solve_ivp(f, (0, T), [1e-3, I0], rtol=1e-9, atol=1e-12, max_step=2e-9, dense_output=True)
T0 = 2*np.pi*np.sqrt(L*C)
# (2) R=19Ω では減衰，R=21Ω では成長
for R, grow in ((19.0, False), (21.0, True)):
    sol = run(R, 300*T0); vv = sol.sol(np.linspace(290*T0, 300*T0, 4000))[0]
    assert (np.abs(vv).max() > 1e-3) == grow, (R, np.abs(vv).max())
# (3)(4) R=80Ω の定常振動
R = 80.0
sol = run(R, 400*T0)
t = np.linspace(380*T0, 400*T0, 200001); v, iL = sol.sol(t)
A_num = (v.max() - v.min())/2
zc = t[1:][(v[:-1] < 0) & (v[1:] >= 0)]; f_num = 1/np.mean(np.diff(zc))
print('A_num', A_num, ' f_num', f_num, ' 1/(2π√LC)', 1/T0)
assert abs(A_num/(2*a*np.sqrt(1 - 1/(g*R))) - 1) < 0.03
assert abs(f_num*T0 - 1) < 0.02
# (5) 平均の電力（整数周期で平均）
n = len(zc) - 1; m = (t >= zc[0]) & (t < zc[-1])
VN = V0 - v[m]; I = IN(VN)
P_src = V0*np.mean(I); P_N = np.mean(VN*I)
dPN = V0*I0 - P_N; dPsrc = P_src - V0*I0
print('dP_src', dPsrc, ' dP_N', dPN, '  A^2/2R', A_num**2/(2*R), ' <v^2>/R', np.mean(v[m]**2)/R)
assert abs(dPsrc) < 2e-6 and abs(dPN/np.mean(v[m]**2/R) - 1) < 1e-3
aa, gg, RR = sp.symbols('a g R', positive=True)
check(__file__, [('1', '極大のV', Vmax), ('1', '極大のI', Imax), ('1', '極小のV', Vmin), ('1', '極小のI', Imin),
                 ('2', 'R_c', 1/g), ('3', 'f', f_num), ('4', 'A', 2*aa*sp.sqrt(1 - 1/(gg*RR))), ('4', 'Aの値', A_num),
                 ('5', '電源の電力の変化', dPsrc), ('5', 'Nの消費電力の減少', dPN), ('5', 'A_∞', 2*aa)],
      vals=[{aa: 0.1, gg: 0.05, RR: 80}, {aa: 0.3, gg: 1.7, RR: 2.5}], tol=3e-2)

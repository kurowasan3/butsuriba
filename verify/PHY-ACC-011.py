# 直列 RLC：回路の微分方程式 L q'' + R q' + q/C = V0 sin ωt を数値積分し，十分たった後の振幅・エネルギー・電力を直接測る
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(V0, R, L, C, w, tend, n=20000):
    f = lambda t, y: [y[1], (V0*np.sin(w*t) - R*y[1] - y[0]/C)/L, V0*np.sin(w*t)*y[1]]
    s = solve_ivp(f, (0, tend), [0, 0, 0], rtol=1e-10, atol=1e-13, dense_output=True, method='DOP853')
    return s
V0, R, L, C = 1.3, 0.5, 2.0, 0.7
w0 = 1/np.sqrt(L*C); tau = 2*L/R
for w in [0.6*w0, w0, 1.3*w0]:
    s = run(V0, R, L, C, w, 40*tau)
    t = np.linspace(30*tau, 30*tau + 2*np.pi/w, 4001)
    q, i, _ = s.sol(t)
    I0 = (i.max() - i.min())/2
    assert abs(I0 - V0/np.sqrt(R**2 + (w*L - 1/(w*C))**2)) < 1e-6
    if w == w0:
        U = 0.5*L*i**2 + q**2/(2*C)
        assert U.max() - U.min() < 1e-6 and abs(U.mean() - L*V0**2/(2*R**2)) < 1e-6
        VC = (q.max() - q.min())/(2*C); assert abs(VC - V0*np.sqrt(L/C)/R) < 1e-6
        T = 2*np.pi/w; P = (s.sol(30*tau + T)[2] - s.sol(30*tau)[2])/T
        assert abs(P - V0**2/(2*R)) < 1e-6
        # 振動が育つ時間：エネルギーが最終値の (1-1/e)^2 に達する時刻は 2L/R 程度（目安 L/R と同じ桁）
        tt = np.linspace(0, 10*tau, 20001); qq, ii, _ = s.sol(tt); UU = 0.5*L*ii**2 + qq**2/(2*C)
        k = np.argmax(UU >= (1 - np.exp(-1))**2*L*V0**2/(2*R**2)*0.999)
        print('育つ時間', tt[k], ' L/R', L/R)
        assert 0.5*L/R < tt[k] < 4*L/R
# 数値
Ln, Cn = 1.0e-4, 1.0e-10
w0n = 1/np.sqrt(Ln*Cn)
r1 = np.sqrt(Ln/Cn)/10; r2 = np.sqrt(Ln/Cn)/0.10
Vs, Rs, Ls, Cs, ws = sp.symbols('V_0 R L C ω', positive=True)
I0s = Vs/sp.sqrt(Rs**2 + (ws*Ls - 1/(ws*Cs))**2)
w0s = sp.solve(sp.diff(Rs**2 + (ws*Ls - 1/(ws*Cs))**2, ws), ws)[0]
vals = [{Vs: 1.3, Rs: 0.5, Ls: 2.0, Cs: 0.7, ws: 0.9}, {Vs: 0.4, Rs: 1.7, Ls: 0.6, Cs: 2.2, ws: 1.6}]
Ui = sp.Rational(1, 2)*Ls*(Vs/Rs)**2
check(__file__, [('1', 'I_0', I0s), ('1', 'ω_0', w0s), ('2', 'U', Ui), ('3', 'V_C', (Vs/Rs)/(w0s*Cs)), ('3', 'ω_0の値', w0n), ('3', 'V_C/V_0', r1),
                 ('4', 'P_0', Vs**2/(2*Rs)), ('4', 'U/P_0', Ui/(Vs**2/(2*Rs))), ('4', 'U/P_0の値', Ln/10),
                 ('5', 'V_C/V_0', r2), ('5', 'U/P_0の値', Ln/0.10)], vals=vals)

# 電池・コイル・2つのコンデンサー：回路の微分方程式を数値積分し，S2 を開く時刻を変えて C1 の最大電圧・電池の仕事を直接求める
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(E, L, C, ts, tend):
    # 状態: V (X の電位), i (コイル電流), W (電池の仕事)
    def f(t, y, Ctot):
        V, i, W = y
        return [i/Ctot, (E - V)/L, E*i]
    s1 = solve_ivp(f, (0, ts), [0, 0, 0], args=(4*C,), rtol=1e-11, atol=1e-13, dense_output=True)
    y1 = s1.y[:, -1]
    s2 = solve_ivp(f, (ts, tend), y1, args=(C,), rtol=1e-11, atol=1e-13, dense_output=True, max_step=(tend - ts)/2000)
    return s1, s2, y1

def compute(E, L, C, th):
    t = np.linspace(0, 4*np.pi*np.sqrt(L*C), 20001)
    s1, _, _ = run(E, L, C, t[-1], t[-1] + 1e-9)
    V = s1.sol(t)[0]; i = s1.sol(t)[1]
    k = np.where((V[1:-1] < V[:-2]) & (V[1:-1] < V[2:]))[0]
    T1 = 4*np.pi*np.sqrt(L*C); Im = i.max()
    T1sim = t[np.argmax(V)]*2   # 最大は半周期
    assert abs(T1sim - T1) < 1e-3
    def after(theta):
        ts = theta/(2*np.pi)*T1
        T2 = 2*np.pi*np.sqrt(L*C)
        s1, s2, y1 = run(E, L, C, ts, ts + 1.2*T2)
        tt = np.linspace(ts, ts + 1.2*T2, 40001); V2 = s2.sol(tt)[0]
        j = np.argmax(V2)
        return V2.max(), s2.sol(tt[j])[2], y1[0], tt[j]
    Vm, W, V0, tm = after(np.pi/2)
    U1 = 0.5*C*Vm**2; U2 = 0.5*3*C*V0**2
    assert abs(W - (U1 + U2)) < 1e-6
    # 周期 T2：S2 を開いた後の最大どうしの間隔
    ts = T1/4; s1, s2, y1 = run(E, L, C, ts, ts + 3*2*np.pi*np.sqrt(L*C))
    tt = np.linspace(ts, ts + 3*2*np.pi*np.sqrt(L*C), 60001); V2 = s2.sol(tt)[0]
    pk = tt[1:-1][(V2[1:-1] > V2[:-2]) & (V2[1:-1] > V2[2:])]
    T2sim = pk[1] - pk[0]
    ths = np.linspace(0.05, 2*np.pi - 0.05, 41)
    vmax = [after(th)[0] for th in ths]
    print('V_max 範囲', min(vmax)/E, max(vmax)/E)
    assert abs(max(vmax)/E - 3) < 1e-3 and abs(min(vmax)/E - 2) < 1e-2
    return dict(T1=T1sim, Im=Im, T2=T2sim, Vm=Vm, V3=after(th)[0], W=W, U1=U1)
Es, Ls, Cs, TH = sp.symbols('E L C θ', positive=True)
sets = [((1.3, 0.7, 0.4, 1.1), None), ((0.6, 1.9, 0.25, 4.0), None)]
sets = [({Es: a, Ls: b, Cs: c, TH: d}, compute(a, b, c, d)) for (a, b, c, d), _ in sets]
pick = lambda k: (lambda s: next(r[k] for v, r in sets if v[Es] == s[Es]))
check(__file__, [('1', 'T_1', pick('T1')), ('1', 'I_m', pick('Im')), ('2', 'T_2', pick('T2')), ('2', 'V_max', pick('Vm')),
                 ('3', 'V_max', pick('V3')), ('3', '最小', 2*Es), ('3', '最大', pick('Vm')),
                 ('4', 'W', pick('W')), ('4', 'U_1', pick('U1'))], vals=[v for v, _ in sets], tol=1e-4)

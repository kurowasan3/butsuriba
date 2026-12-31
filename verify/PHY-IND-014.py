# もれのない変圧器＋ダイオード：わずかにもれのある結合 M=(1-ε)√(L1L2)、S を「小さな/大きな抵抗」、D を「順方向 0・逆方向大の抵抗」に置きかえ、
# 回路方程式 [L1 M; M L2] dI/dt = v をそのまま数値積分して解き直す（解説の「L1I1+MI2 の連続」は使わない）
import numpy as np
from scipy.integrate import solve_ivp

EPS = 1e-6; RS_OPEN = 1e4
def sim(s, edges):
    """edges：[(t0, t1, S が閉じているか)…]。D は「導通（v2=-R I2）」「遮断（I2=0）」の2状態を事象で切りかえる"""
    L1, L2, R, V0 = s['L_1'], s['L_2'], s['R'], s['V_0']
    M = (1-EPS)*np.sqrt(L1*L2); Ai = np.linalg.inv(np.array([[L1, M], [M, L2]]))
    y = np.zeros(4); segs = []
    for t0, t1, closed in edges:
        Rs = 1e-9 if closed else RS_OPEN
        t = t0; on = (not closed) or y[1] > 0
        while t < t1:
            if on:
                def rhs(t, y):
                    d = Ai@np.array([V0 - Rs*y[0], -R*y[1]])
                    return [d[0], d[1], V0*y[0], R*y[1]**2]
                ev = lambda t, y: y[1]; ev.terminal = True; ev.direction = -1
            else:
                def rhs(t, y):
                    dI1 = (V0 - Rs*y[0])/L1
                    assert M*dI1 > 0                      # 遮断中の D には逆方向の電圧（X2 が高電位）
                    return [dI1, 0.0, V0*y[0], 0.0]
                ev = None
            r = solve_ivp(rhs, [t, t1], y, method='Radau', rtol=1e-10, atol=1e-13, dense_output=True, first_step=1e-10, events=ev)
            assert r.success
            segs.append((t, r.t[-1], r.sol)); y = r.y[:, -1].copy(); t = r.t[-1]
            if on and r.status == 1:                      # I2 が 0 になった → D は遮断
                y[1] = 0.0; on = False
            if not closed: assert on                     # 開いている間は D が導通し続ける
    def at(t):
        for a, b, f in segs:
            if a <= t <= b: return f(t)
        raise ValueError(t)
    return at

def single(s):
    L1, L2, R, V0, T = s['L_1'], s['L_2'], s['R'], s['V_0'], s['T']
    tau = L2/R; M = np.sqrt(L1*L2)
    sol = sim(s, [(0, T, True), (T, T+20*tau, False)])
    class _R: pass
    r = _R(); r.sol = sol
    tq = s['t']*T                                     # 0<t<T の一点
    I1q, I2q = r.sol(tq)[:2]
    assert I2q == 0
    # D の電圧 = コイル2の X2–Y2 間電圧（I2=0 なので v2 = M dI1/dt）
    dI1 = (r.sol(tq+1e-6*T)[0]-r.sol(tq-1e-6*T)[0])/(2e-6*T); vD = M*dI1
    # 開いた直後（漏れによる速い過渡のあと）
    ta = T + 1e-4*tau; I2a = r.sol(ta)[1]
    I1a = r.sol(ta)[0]; vS = RS_OPEN*I1a                   # 開いた S の両端電圧 = Rs·I1
    # t>T の一点
    tb = T + s['u']*tau; I2b = r.sol(tb)[1]
    _, _, work, heat = r.sol(T+20*tau)
    work_T = r.sol(T*(1-1e-9))[2]
    return dict(I1=I1q, vD=vD, I2=I2a*np.exp(1e-4), vS=vS, I2b=I2b, heat=heat, work=work_T, t=tq, tb=tb)

def periodic(s):
    L1, L2, R, V0, T, Tp = s['L_1'], s['L_2'], s['R'], s['V_0'], s['T'], s["T'"]
    tau = L2/R; P = T+Tp; n = int(np.ceil(25*tau/P))+5
    edges = [e for k in range(n) for e in ((k*P, k*P+T, True), (k*P+T, (k+1)*P, False))]
    at = sim(s, edges)
    h1, h0 = at(n*P)[3], at((n-1)*P)[3]
    return h1-h0

sets = [{'L_1': 1.0, 'L_2': 4.0, 'R': 2.0, 'V_0': 1.0, 'T': 1.0, "T'": 1.5, 't': 0.4, 'u': 0.7},
        {'L_1': 0.5, 'L_2': 0.2, 'R': 0.3, 'V_0': 2.0, 'T': 0.4, "T'": 0.3, 't': 0.8, 'u': 1.6}]
cache = {}
def G(k):
    def f(s):
        s = next(o for o in sets if o['L_1'] == s['L_1'])     # vals（M・τ・t を足した組）からもとの組へ
        key = tuple(sorted(s.items()))
        if key not in cache:
            d = single(s); d['Pbar'] = periodic(s)/(s['T']+s["T'"]); cache[key] = d
        return cache[key][k]
    return f
for s in sets:
    assert abs(G('heat')(s)/G('work')(s) - 1) < 1e-3          # ジュール熱 = 電池の仕事
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [dict(s, M=np.sqrt(s['L_1']*s['L_2']), τ=s['L_2']/s['R'], t=G('t')(s)) for s in sets]
vb = [dict(v, t=G('tb')(s)) for v, s in zip(vals, sets)]
check(__file__, [('1', 'I_1', G('I1')), ('1', 'Dの電圧', G('vD')), ('2', 'I_2', G('I2')), ('2', 'Sの電圧', G('vS')),
                 ('3', 'ジュール熱の総量', G('heat')), ('4', 'P̄', G('Pbar'))], vals=vals, tol=2e-3,
      skip={('3', 't>TのI_2'): '時刻 t を変えて下で照合'})
check(__file__, [('3', 't>TのI_2', G('I2b'))], vals=vb, tol=2e-3,
      skip={('1', 'I_1'): '上', ('1', 'Dの電圧'): '上', ('2', 'I_2'): '上', ('2', 'Sの電圧'): '上', ('3', 'ジュール熱の総量'): '上', ('4', 'P̄'): '上'})

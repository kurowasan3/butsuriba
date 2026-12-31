# 2容器の弁：A・B の物質量とエネルギーの収支を小さな熱量の刻みで数値的にたどり（陽解法），温度・熱量を照合
import numpy as np
def run(p0, D, T0, V=1.0, R=1.0, pend=None, steps=200000):
    nA = nB = p0*V/(R*T0); UA = UB = 1.5*p0*V; Q = 0.0
    pA = p0; pend = pend if pend is not None else p0 + D
    # 弁が開くまで：定積
    Q1 = 1.5*D*V; UA += Q1; Q += Q1; T1 = UA/(1.5*nA*R)
    hist = []
    dQ = (3*V*(pend - p0))/steps
    for _ in range(steps):
        UA += dQ; Q += dQ
        TA = UA/(1.5*nA*R); pA = nA*R*TA/V; pB = UB/(1.5*V)
        # 圧力差が Δ を超えた分だけ移す：dn を解く（UA, UB の運ぶエネルギー 5/2 R TA dn）
        ex = pA - pB - D
        if ex > 0:
            # pA' = (UA - 2.5 R TA dn)/(1.5V), pB' = (UB + 2.5 R TA dn)/(1.5V) → pA'-pB' = D
            dn = (UA - UB - 1.5*V*D)/(2*2.5*R*TA)
            UA -= 2.5*R*TA*dn; UB += 2.5*R*TA*dn; nA -= dn; nB += dn
        pA, pB = UA/(1.5*V), UB/(1.5*V)
        hist.append((pA, UA/(1.5*nA*R)))
        if pB >= pend - 1e-12: break
    TA = UA/(1.5*nA*R); TB = UB/(1.5*nB*R)
    return T1, Q1, Q, TA, TB, pA, hist
vals = [dict(p_0=1.0, Δ=0.4, T_0=1.0, V=1.0, p_A=1.6, T_1=1.4), dict(p_0=2.0, Δ=0.5, T_0=1.5, V=1.0, p_A=2.7, T_1=1.875)]
def F(k):
    def f(s):
        return run(s['p_0'], s['Δ'], s['T_0'], s['V'], steps=20000)[k]
    return f
def TAp(s):
    T1, Q1, Q, TA, TB, pA, h = run(s['p_0'], s['Δ'], s['T_0'], steps=20000)
    ps, Ts = np.array(h).T
    return float(np.interp(s['p_A'], ps, Ts))*s['T_1']/T1
r = run(1.0e5, 5.0e4, 300.0, steps=50000)
print(r[:6])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'T_1', F(0)), ('1', 'Q_1', F(1)), ('2', 'Q_2', F(2)), ('3', 'T_A', TAp)], vals=vals, tol=1e-3,
      skip={('4', "T_A'"): '下で照合', ('4', "T_B'"): '下で照合'})
check(__file__, [('4', "T_A'", float(f'{r[3]:.2g}')), ('4', "T_B'", float(f'{r[4]:.2g}'))], tol=1e-6,
      skip={('1', 'T_1'): '上で照合', ('1', 'Q_1'): '上で照合', ('2', 'Q_2'): '上で照合', ('3', 'T_A'): '上で照合'})

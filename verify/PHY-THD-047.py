# ばね付きピストンで蒸気を圧縮：板 P の位置を少しずつ動かし，つり合いを数値で解いて手の仕事 ∫F dX と放熱を足し上げる
import math, sympy as sp
from scipy.optimize import brentq
def run(n, R, T, S, k, V1, ps, L, d):
    # 状態：蒸気の量 nv（凝縮で減る），体積 V．つり合い：k x = p S，板の位置 X = ピストン位置 + x，ピストン位置 = V/S
    def p_of(V, nv): return min(nv * R * T / V, ps)
    X = lambda V, nv: V / S - p_of(V, nv) * S / k            # 左向きを正にとった板の座標（小さいほど左）
    nv = n; V = V1; X0 = X(V1, n); Wh = 0.0; Q = 0.0
    Vc = n * R * T / ps
    N = 20000
    # 段階1：V1 → Vc（液体なし）
    for i in range(N):
        Va = V1 + (Vc - V1) * i / N; Vb = V1 + (Vc - V1) * (i + 1) / N
        Fm = (p_of(Va, n) + p_of(Vb, n)) / 2 * S
        Wh += Fm * (X(Va, n) - X(Vb, n)); Q += (p_of(Va, n) + p_of(Vb, n)) / 2 * (Va - Vb)
    D = X0 - X(Vc, n); W1, Q1 = Wh, Q
    # 段階2：板をさらに d 動かす．圧力 ps 一定 → 板の移動＝ピストンの移動
    Xc = X(Vc, n); Vend = brentq(lambda V: (Xc - (V / S - ps * S / k)) - d, 1e-12, Vc)
    dn = n - ps * Vend / (R * T)
    W2 = ps * S * (Xc - (Vend / S - ps * S / k)); Q2 = L * dn
    return dict(D=D, W1=W1, Q1=Q1, dn=dn, W2=W2, Q2=Q2, Vc=Vc, piston=(Vc - Vend) / S)
n, R, T, S, k, V1, ps, L, d = sp.symbols('n R T S k V_1 p_s L d', positive=True)
vals = [{n: 0.5, R: 8.31, T: 300, S: 0.01, k: 2.0e5, V1: 0.02, ps: 1.0e5, L: 4.0e4, d: 0.05},
        {n: 0.2, R: 8.31, T: 350, S: 0.004, k: 5.0e4, V1: 0.01, ps: 9.0e4, L: 3.0e4, d: 0.1}]
def num(key):
    def f(s):
        r = run(*(float(s[x]) for x in (n, R, T, S, k, V1, ps, L, d)))
        assert abs(r['piston'] - float(s[d])) < 1e-9 * float(s[d])
        return r[key]
    return f
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'x_1', n * R * T * S / (k * V1)), ('2', 'V_c', num('Vc')), ('2', 'D', num('D')), ('3', 'W_1', num('W1')), ('3', 'Q_1', num('Q1')),
                 ('4', 'Δn', num('dn')), ('4', 'W_2', num('W2')), ('4', 'Q_2', num('Q2')),
                 ('5', 'Q_2/W_2', lambda s: num('Q2')(s) / num('W2')(s)), ('5', '比の値', float(f'{4.1e4 / (8.3 * 373):.2g}'))], vals=vals, tol=1e-6)

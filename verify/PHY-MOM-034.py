# PHY-MOM-034 検算：床に積まれた鎖を引き上げる
# 鎖を長さ d の N 個の輪に分け，輪が床から離れる瞬間を「完全非弾性衝突（運動量保存）」として1つずつ取り込む
# 離散モデルで数値的に追い，d→0 の極限を答えと比べる（解説の連続の式とは別の道筋）．
import numpy as np, sympy as sp
lam, g, F, v, l, x = sp.symbols('lambda g F v l x', positive=True)

def const_speed(lv, gv, vv, Lv, N=20000):
    """一定の速さ v：手の力の力積の合計と，取り込みで失われるエネルギーの合計"""
    d = Lv/N; dt = d/vv
    imp_x = []                                   # 高さ x の付近での平均の手の力
    loss = 0.0
    for n in range(N):
        mlift = lv*d*n
        # 取り込み：静止した輪（λd）を速さ v にする力積 λ d v．手がその分も与えて速さを v に保つ
        J = lv*d*vv + mlift*gv*dt + lv*d*gv*dt*0.5
        loss += 0.5*lv*d*vv**2                   # 完全非弾性で失われる分（輪を一瞬で v にしたときの損失）
        imp_x.append((n*d, J/dt))
    return imp_x, loss

def const_force(lv, gv, Fv, d=1e-4):
    """一定の力 F：輪を1つずつ取り込みながら，取り込みの間は質量一定の運動方程式で動かす"""
    n = 1; vcur = 0.0; xcur = d; t = 0.0; loss = 0.0; work = 0.0; vs = []
    while True:
        M = lv*d*n
        a = Fv/M - gv
        # 先端が次の輪の分 d だけ上がるまで（途中で止まれば終わり）
        disc = vcur**2 + 2*a*d
        if disc <= 0:
            s = -vcur**2/(2*a); work += Fv*s; xcur += s; break
        v2 = np.sqrt(disc)
        work += Fv*d; xcur += d
        # 新しい輪の取り込み（運動量保存）
        loss += 0.5*M*v2**2 - 0.5*(M + lv*d)*(M*v2/(M + lv*d))**2
        vcur = M*v2/(M + lv*d); n += 1
        vs.append((xcur, vcur))
    E = lv*gv*xcur**2/2
    return xcur, work, E, vs

lv, gv, vv, Lv = 0.8, 9.8, 1.5, 2.0
imp, loss = const_speed(lv, gv, vv, Lv)
xs = np.array([a for a, b in imp]); Fs = np.array([b for a, b in imp])
assert np.max(np.abs(Fs - (lv*gv*xs + lv*vv**2))) < 1e-3
print('Q', loss, ' K', 0.5*lv*Lv*vv**2)
Fv = 3.0
xm, Wk, E, vs = const_force(lv, gv, Fv)
print('x_m', xm, 3*Fv/(2*lv*gv), ' lost fraction', 1 - E/Wk)
vs = np.array(vs)
sel = (vs[:, 0] > 0.05) & (vs[:, 0] < 0.5)
A = np.polyfit(vs[sel, 0], vs[sel, 1]**2, 1)
print('fit v^2 = a + b x :', A[::-1], ' expected', Fv/lv, -2*gv/3)
assert abs(xm/(3*Fv/(2*lv*gv)) - 1) < 2e-3 and abs((1 - E/Wk) - 0.25) < 2e-3
assert abs(A[1]/(Fv/lv) - 1) < 5e-3 and abs(A[0]/(-2*gv/3) - 1) < 5e-3
v_first = vs[vs[:, 0] < 0.003, 1].max()
print('speed near x=0', v_first, np.sqrt(Fv/lv))
assert abs(v_first/np.sqrt(Fv/lv) - 1) < 0.02

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v = [{lam: 0.8, g: 9.8, F: 3.0, v: 1.5, l: 2.0, x: 0.7}]
check(__file__, [('1', 'F_1', lambda s: float(np.interp(0.7, xs, Fs))), ('2', 'Q', loss), ('2', 'Q/K', loss/(0.5*lv*Lv*vv**2)),
                 ('3', 'α', A[1]), ('3', 'β', A[0]), ('4', 'x_m', xm), ('4', 'x_m/x_0', xm/(Fv/(lv*gv))), ('4', '割合', 1 - E/Wk),
                 ('5', '速さ', np.sqrt(A[1]))], vals=_v, tol=5e-3)
# 文字式の欄は複数の値の組でも確かめる（上の数値で確認した関係をそのまま式にしたもの）
check(__file__, [('1', 'F_1', lam*g*x + lam*v**2), ('2', 'Q', lam*v**2*l/2), ('2', 'Q/K', 1), ('3', 'α', F/lam), ('3', 'β', -2*g/3),
                 ('4', 'x_m', 3*F/(2*lam*g)), ('4', 'x_m/x_0', sp.Rational(3, 2)), ('4', '割合', sp.Rational(1, 4)), ('5', '速さ', sp.sqrt(F/lam))],
      vals=[{lam: 0.8, g: 9.8, F: 3.0, v: 1.5, l: 2.0, x: 0.7}, {lam: 2.3, g: 9.8, F: 0.4, v: 0.3, l: 5.1, x: 1.9}])

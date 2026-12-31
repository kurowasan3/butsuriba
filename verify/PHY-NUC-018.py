# 飛行時間型 PET：対消滅の点から γ 線を飛ばして到着時刻を「測り」，答えの式で位置に戻るかを見る．運動する対はローレンツ変換で γ 線のエネルギーを出す
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
rng = np.random.default_rng(3)
c = 3.0e8; L = 0.80
# (1) β+ 崩壊：A は同じ，Z は 1 減る（電荷保存：9 = Z + 1）
A, Z = 18, 9 - 1
# (3) 到着時刻の差
for x0 in rng.uniform(-L/2, L/2, 5):
    t0 = rng.uniform(0, 1e-6)
    tA = t0 + abs(x0 - (-L/2))/c; tB = t0 + abs(L/2 - x0)/c
    assert abs(c*(tA - tB)/2 - x0) < 1e-12
# (4) 誤差：τ を δτ ずらしたときの x の変化
dx = c*4.0e-10/2; dtau = 2*5.0e-3/c
# (2)(5) 運動する対：重心系では2個の γ 線が逆向きに mc^2... 重心系のエネルギー E*/2 をローレンツ変換
m, cc = 0.7, 1.9
for (Ek, P) in [(0.0, 0.0), (0.3, 0.2), (1.1, -0.6)]:
    Etot = 2*m*cc**2 + Ek                                   # 運動エネルギー Ek をもつ対
    if (Etot**2 - (P*cc)**2) <= 0: continue
    Ms = np.sqrt(Etot**2 - (P*cc)**2)                       # 重心系の全エネルギー
    beta = P*cc/Etot; g = 1/np.sqrt(1 - beta**2)
    EB = g*(Ms/2)*(1 + beta); EA = g*(Ms/2)*(1 - beta)    # +x 向き（B）と -x 向き（A）
    assert abs(EB - EA - P*cc) < 1e-12 and abs(EA + EB - Etot) < 1e-12
    if P == 0: E2 = EA; assert abs(E2 - m*cc**2) < 1e-12
    # 光の速さは光源によらない：到着時刻はローレンツ変換後も距離/c（ここでは x 軸上の光の世界線 x = ±c t が不変であることで確認）
    xe, te = 0.13, 0.0
    for sgn in (+1, -1):
        # 重心系で速さ c の光 → 実験室系の速さ
        u = sgn*cc; ulab = (u + beta*cc)/(1 + u*beta/cc)
        assert abs(abs(ulab) - cc) < 1e-12
mm, cs, tau, Ps = sp.symbols('m c τ P', positive=True)
xs = sp.solve(sp.Eq(tau, ((sp.Symbol('x') + sp.Symbol('L')/2) - (sp.Symbol('L')/2 - sp.Symbol('x')))/cs), sp.Symbol('x'))[0]
vals = [{mm: 0.7, cs: 1.9, tau: 0.37, Ps: 0.45}, {mm: 1.3, cs: 0.8, tau: 1.2, Ps: 0.21}]
check(__file__, [('1', '質量数', A), ('1', '原子番号', Z), ('2', 'E', mm*cs**2), ('3', 'x', xs),
                 ('4', 'δx', dx), ('4', 'δτ', dtau), ('5', '(i) E_B-E_A', Ps*cs)], vals=vals, tol=2e-2)

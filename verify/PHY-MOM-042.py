# PHY-MOM-042 検算：V 字形のみぞをつくる2つの台と円柱
# 解説の運動方程式とは別に，台の位置 xP, xQ を一般化座標とするラグランジュ方程式で加速度を求め，
# 垂直抗力は P，Q の運動方程式から逆算する．さらに数値で位置を進め，R が両斜面に接し続けることを確かめる．
import numpy as np, sympy as sp
M, g, h, t = sp.symbols('M g h t', positive=True)
aP_, aQ_ = sp.symbols('a_P a_Q')
xP, xQ = sp.Function('xP')(t), sp.Function('xQ')(t)
# 接触：R の中心と各斜面の距離一定 → xR = (xP+xQ)/2 + c1, yR = (xP-xQ)/2 + c2（幾何から直接）
c = sp.symbols('c1 c2')
xR, yR = sp.symbols('xR yR')
# P の斜面（右下がり 45°）：点 (xP+u, -u) の直線．R の中心からの距離 (xR - xP + yR)/√2 が一定
# Q の斜面（左下がり 45°）：距離 (-(xR - xQ) + yR)/√2 が一定 → 2式を xR, yR について解く
sol = sp.solve([sp.Eq(xR - xP + yR, c[0]), sp.Eq(-(xR - xQ) + yR, c[1])], [xR, yR])
XR, YR = sol[xR], sol[yR]
T = M*xP.diff(t)**2/2 + 3*M*xQ.diff(t)**2/2 + 2*M*(XR.diff(t)**2 + YR.diff(t)**2)/2
U = 2*M*g*YR
L = T - U
eqs = [sp.diff(L.diff(q.diff(t)), t) - L.diff(q) for q in (xP, xQ)]
acc = sp.solve(eqs, [xP.diff(t, 2), xQ.diff(t, 2)])
aP, aQ = sp.simplify(acc[xP.diff(t, 2)]), sp.simplify(acc[xQ.diff(t, 2)])
ax = sp.simplify(XR.diff(t, 2).subs({xP.diff(t, 2): aP, xQ.diff(t, 2): aQ}))
ay = sp.simplify(YR.diff(t, 2).subs({xP.diff(t, 2): aP, xQ.diff(t, 2): aQ}))
print('aP', aP, ' aQ', aQ, ' ax', ax, ' ay', ay)
# 垂直抗力：P は水平に R から -N_P/√2，Q は +N_Q/√2 を受ける
NP = sp.simplify(-sp.sqrt(2)*M*aP); NQ = sp.simplify(sp.sqrt(2)*3*M*aQ)
t1 = sp.sqrt(2*h/(-ay))
vP, vQ = sp.Abs(aP)*t1, sp.Abs(aQ)*t1
dxR = sp.simplify(ax*t1**2/2)
Nfloor = sp.simplify(6*M*g + 2*M*ay)
print('NP', NP, 'NQ', NQ, 't1', sp.simplify(t1), 'dxR', dxR, 'N', Nfloor)
# 数値：位置を進めて，R と各斜面の距離が一定（=半径）であることを確認（加速度が一定なので解析的に進める）
f = lambda e: float(e.subs({M: 1.3, g: 9.8, h: 0.4}))
P0, Q0 = np.array([0.0, 0.0]), np.array([0.6, 0.0])      # 各斜面の下端
rad = 0.2
R0 = np.array([0.3, -0.0]) + np.array([0, rad*np.sqrt(2) - 0.3])   # 対称な位置（両斜面から距離 rad）
nP, nQ = np.array([1, 1])/np.sqrt(2), np.array([-1, 1])/np.sqrt(2)
for tt in np.linspace(0, f(t1), 7):
    P = P0 + np.array([f(aP)*tt**2/2, 0]); Q = Q0 + np.array([f(aQ)*tt**2/2, 0]); R = R0 + np.array([f(ax), f(ay)])*tt**2/2
    dP, dQ = (R - P) @ nP, (R - Q) @ nQ
    assert abs(dP - rad) < 1e-12 and abs(dQ - rad) < 1e-12, (dP, dQ)
# 運動量・エネルギー
assert sp.simplify(M*aP + 3*M*aQ + 2*M*ax) == 0
E = M*vP**2/2 + 3*M*vQ**2/2 + M*(ax**2 + ay**2)*t1**2 - 2*M*g*h
assert sp.simplify(E) == 0

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_v = [{M: 1.3, g: 9.8, h: 0.4, aP_: -0.7, aQ_: 1.9}, {M: 0.4, g: 9.8, h: 2.2, aP_: 2.3, aQ_: 0.6}]
check(__file__, [('1', 'a_x', sp.simplify(XR.diff(t, 2)).subs({xP.diff(t, 2): aP_, xQ.diff(t, 2): aQ_})),
                 ('1', 'a_y', sp.simplify(YR.diff(t, 2)).subs({xP.diff(t, 2): aP_, xQ.diff(t, 2): aQ_})),
                 ('2', 'a_P', aP), ('2', 'a_Q', aQ), ('2', 'N_P', NP), ('2', 'N_Q', NQ),
                 ('3', 't_1', t1), ('3', 'v_P', vP), ('3', 'v_Q', vQ), ('4', '距離', sp.Abs(dxR)), ('5', 'N', Nfloor)], vals=_v)
assert dxR.subs({h: 1}) < 0      # 左向き

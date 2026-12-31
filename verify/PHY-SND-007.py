# PHY-SND-007 波面の到着時刻を直接追い，受ける振動数を（出した時刻の間隔）/（届いた時刻の間隔）から求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from scipy.optimize import brentq
from anscheck import check
def arrive_direct_moving_obs(te, c, v, x0):      # S は x=0 に静止，O は x0+v t で遠ざかる
    return brentq(lambda t: c * (t - te) - (x0 + v * t), te, te + 1e6)
def arrive_reflect_moving_obs(te, c, v, x0, W):  # 壁 x=W で反射して O（x0+v t）へ
    return brentq(lambda t: c * (t - te) - (W + (W - (x0 + v * t))), te, te + 1e6)
def board_times(te, c, w, X0):                   # P(x=0) から出て，x=X0-w t の反射板で反射して P に戻る
    tr = brentq(lambda t: c * (t - te) - (X0 - w * t), te, te + 1e6)
    return tr, tr + (X0 - w * tr) / c
def freq(fun, f, h=1e-3):                        # 1 周期ごとの波面 → 振動数
    T = 1 / f; t1, t2 = fun(0.0), fun(1000 * T)
    return 1000 / (t2 - t1)
f_, c_, v_, w_ = 845.0, 340.0, 3.0, 2.0
f, c, v, w = sp.symbols('f c v w', positive=True)
def F1(s): return freq(lambda te: arrive_direct_moving_obs(te, s[c], s[v], 5.0), s[f])
def F2(s): return freq(lambda te: arrive_reflect_moving_obs(te, s[c], s[v], 5.0, 200.0), s[f])
def Fb(s): return freq(lambda te: board_times(te, s[c], s[w], 300.0)[0], s[f])
def Fr(s): return freq(lambda te: board_times(te, s[c], s[w], 300.0)[1], s[f])
sets = [{f: 845.0, c: 340.0, v: 3.0, w: 2.0}, {f: 500.0, c: 330.0, v: 11.0, w: 25.0}]
# (3) うなり 10 Hz から w を数値で解く
w3 = brentq(lambda ww: Fr({f: 845.0, c: 340.0, w: ww}) - 845.0 - 10.0, 0.1, 20)
# (4) 鏡像を速さ 2w の音源とみなした値はずれる（2 次の差）
img = 845 * 340 / (340 - 2 * w3); assert abs((img - 845) - 10) > 0.05
eps = sp.symbols('epsilon')
assert sp.series((1 + eps) / (1 - eps) - 1 / (1 - 2 * eps), eps, 0, 2).removeO() == 0
check(__file__, [('1', 'f_1', F1), ('1', 'f_2', F2), ('1', 'うなりの振動数', lambda s: F2(s) - F1(s)),
                 ('2', '反射板が受ける振動数', Fb), ('2', '反射音の振動数', Fr), ('2', 'f_b', lambda s: Fr(s) - s[f]), ('3', 'w', round(w3, 1))],
      vals=sets, tol=1e-6)

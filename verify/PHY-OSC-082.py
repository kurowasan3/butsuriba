# PHY-OSC-082 : ブランコを押す（線形の単振動＋一定の減衰率を数値で何周期も回して定常状態を求める）
import numpy as np, sympy as sp, sys, pathlib
m, J, r, g, l, v = sp.symbols('m J r g l v', positive=True)
def steady(mv, Jv, rv, gv, lv, method, N=400):
    w = np.sqrt(gv/lv)
    # 状態：(x, u)（弧に沿った変位と速度）。押すのは A：最下点前向き通過、B：後ろの端（x<0, u=0）
    x, u = 0.0, 0.0; amp_before = None; work = None
    for _ in range(N):
        # 押す瞬間の状態を作る
        A = np.hypot(x, u/w)
        if method == 'A':
            x, u = 0.0, A*w
        else:
            x, u = -A, 0.0
        amp_before = A; u0 = u
        u = u + Jv/mv
        work = 0.5*mv*(u**2 - u0**2)
        # 1周期の単振動（状態は同じに戻る）のあと振幅を r 倍
        x, u = rv*x, rv*u
    return amp_before/lv, work, amp_before*w
mv, Jv, rv, gv, lv = 25.0, 12.0, 0.8, 9.8, 2.2
aA, WA, v1 = steady(mv, Jv, rv, gv, lv, 'A'); aB, WB, _ = steady(mv, Jv, rv, gv, lv, 'B')
print(aA/aB, WA*mv/Jv**2, WB*mv/Jv**2)
assert abs(aA/aB - 3) < 1e-9 and abs(WA*mv/Jv**2 - 4.5) < 1e-9 and abs(WB*mv/Jv**2 - 0.5) < 1e-9
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [{m: 25.0, J: 12.0, r: 0.8, g: 9.8, l: 2.2, v: 1.3}, {m: 30.0, J: 5.0, r: 0.93, g: 9.8, l: 1.7, v: 0.4}]
vp = v + J/m
check(__file__, [('1', "v'", vp), ('1', 'W', sp.Rational(1, 2)*m*(vp**2 - v**2)),
                 ('2', 'v_1', lambda s: steady(s[m], s[J], s[r], s[g], s[l], 'A')[2]),
                 ('2', 'θ_A', lambda s: steady(s[m], s[J], s[r], s[g], s[l], 'A')[0]),
                 ('3', 'θ_B', lambda s: steady(s[m], s[J], s[r], s[g], s[l], 'B')[0]),
                 ('4', 'θ_A/θ_B', aA/aB), ('4', 'W_A', lambda s: steady(s[m], s[J], 0.8, s[g], s[l], 'A')[1]),
                 ('4', 'W_B', lambda s: steady(s[m], s[J], 0.8, s[g], s[l], 'B')[1])], vals=vals, tol=1e-6)

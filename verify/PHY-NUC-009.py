# 薄い箔を通したイオンの流れ：個々のイオンの崩壊を乱数でまねた「実験」と，崩壊の連鎖の微分方程式の数値積分で答えを確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
rng = np.random.default_rng(1)

# (1) 加速：エネルギー保存
m, q, V0 = 1.6e-26, 1.6e-19, 4.5e5
v = np.sqrt(2*q*V0/m)
# (3) 個々のイオンの崩壊時刻を指数分布でつくり，放出位置 x = v t をスリットで数える
T_true = 1.0e-9; N = 4_000_000
xs = v*rng.exponential(T_true/np.log(2), N)
w = 0.2e-3
cnt = lambda x: np.count_nonzero((xs >= x) & (xs < x + w))
r = cnt(3.0e-3)/cnt(12.0e-3)
print('ratio', r)
T_est = (12.0e-3 - 3.0e-3)/(v*np.log2(8.0))      # 比 8.0 から
assert abs(np.log2(r) - 3) < 0.05

# (2) 区間で毎秒出る光子数：正確な差 n0(2^{-x/vT} - 2^{-(x+w)/vT}) と答えの近似式を w→0 で比べる
n0, wv, xv, vv, Tv = sp.symbols('n_0 w x v T', positive=True)
exact = n0*(2**(-xv/(vv*Tv)) - 2**(-(xv + wv)/(vv*Tv)))
approx = sp.diff(exact, wv).subs(wv, 0)*wv          # w について1次
# (4) 連鎖 B→A→(放出)：微分方程式を数値積分し，遠方の2点での見かけの半減期と途中の値を調べる
def chain(TA, TB, nA, nB, x):
    lA, lB = np.log(2)/TA, np.log(2)/TB
    s = solve_ivp(lambda t, y: [-lB*y[0], lB*y[0] - lA*y[1]], (0, x[-1]/v), [nB, nA], t_eval=x/v, rtol=1e-11, atol=1e-22)
    return lA*s.y[1]                                 # 単位時間に A から出る光子（距離あたりに直すと同じ比）
xg = np.linspace(0, 60*v*T_true, 6001)
for TB, nA, nB in [(3e-9, 1.0, 0.4), (1.7e-9, 1.0, 0.3)]:
    R = chain(T_true, TB, nA, nB, xg)
    # 遠い2点
    i, j = 4000, 5000
    Tfar = (xg[j] - xg[i])/(v*np.log2(R[i]/R[j]))
    assert abs(Tfar/TB - 1) < 1e-3, Tfar
    # 近い2点（(3) と同じ 3 mm と 12 mm）での見かけの半減期は T と TB の間
    Rn = chain(T_true, TB, nA, nB, np.array([0, 3.0e-3, 12.0e-3]))
    Tn = 9.0e-3/(v*np.log2(Rn[1]/Rn[2]))
    assert T_true < Tn < TB, Tn
    # 形 a 2^{-x/vT} + b 2^{-x/vTB} で b>0
    b = Rn[0]*0 + (np.log(2)/T_true)*(np.log(2)/TB)*nB/((np.log(2)/T_true) - np.log(2)/TB)
    a = (np.log(2)/T_true)*nA - b
    assert b > 0 and a > 0                           # 問題文の「a, b は正」の場合
    print('TB', TB, 'far', Tfar, 'near', Tn)

TB_ = sp.symbols('T_B', positive=True)
vals = [{n0: 2.3, wv: 0.4, xv: 1.7, vv: 1.3, Tv: 0.9, TB_: 2.6}, {n0: 0.8, wv: 1.1, xv: 0.3, vv: 2.2, Tv: 1.6, TB_: 4.1}]
check(__file__, [('1', 'v', sp.sqrt(2*sp.Symbol('q')*sp.Symbol('V_0')/sp.Symbol('m'))), ('1', 'v の値', v),
                 ('2', 'R(x)', approx), ('3', 'T', T_est), ('4', '(i) 半減期', TB_)],
      vals=[dict(s, q=1.7, V_0=2.1, m=0.6) for s in vals], tol=1e-6)

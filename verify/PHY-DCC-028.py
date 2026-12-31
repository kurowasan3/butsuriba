# PHY-DCC-028 検算：運動量の時間発展を小さな時間刻みで直接追い（反射の跳びも入れて），周期・振動の幅・平均の運動量を数値で求める
import sys, pathlib, math
import numpy as np, sympy as sp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def simulate(F, P, m, tau, tmax, dt):
    """dp/dt = F - p/tau（tau=None は抵抗なし）を半陰的オイラーで追い，p >= P で p -> -P（跳び）。x も積分"""
    p = x = t = 0.0
    T, X, J = [0.0], [0.0], []
    while t < tmax:
        dp = (F - (p/tau if tau else 0.0))*dt
        if p + dp >= P:
            J.append(t + dt*(P - p)/dp); p = -P
        else:
            x += (p + dp/2)/m*dt; p += dp
        t += dt; T.append(t); X.append(x)
    return np.array(T), np.array(X), np.array(J)

eN, bN, hN, mN, tau, nN = 1.3, 0.9, 2.1, 0.8, 1.1, 2.0
P = hN/(2*bN); Ec = P/(eN*tau)
E4 = 5/3*Ec                                  # 全部の欄をこの電場の値で比べる
# (1)(2) 抵抗なし
T1, X1, J1 = simulate(eN*E4, P, mN, None, 25.0, 2e-5)
t1 = J1[0]; fB = 1/np.mean(np.diff(J1))
k = T1 > J1[0]; width = X1[k].max() - X1[k].min()
vbar = (X1[T1 < J1[-1]][-1] - X1[k][0])/(J1[-1] - J1[0])
# (3) 弱い電場（2つの値）で定常の運動量 → 電流密度は E に比例（E4 の値に比例で延ばして照合）
ps = []
for r in (0.4, 0.8):
    T3, X3, J3 = simulate(eN*r*Ec, P, mN, tau, 30*tau, 1e-4)
    assert len(J3) == 0
    ps.append((X3[-1] - X3[-2])/(T3[-1] - T3[-2])*mN)
assert abs(ps[1]/ps[0] - 2) < 1e-3
j4 = nN*eN*ps[1]/mN*(E4/(0.8*Ec))
# しきい値：E がわずかに Ec を越えると反射が起こり，わずかに下なら起こらない
assert len(simulate(eN*1.02*Ec, P, mN, tau, 40*tau, 1e-4)[2]) > 0 and len(simulate(eN*0.98*Ec, P, mN, tau, 40*tau, 1e-4)[2]) == 0
# (4) 強い電場：周期と（跳びを含む）p の時間平均 = m × 平均の速度
def strong(E, dt):
    T4, X4, J4 = simulate(eN*E, P, mN, tau, 40*tau, dt)
    a, b = J4[2], J4[-1]
    xa = np.interp(a, T4, X4); xb = np.interp(b, T4, X4)
    return np.mean(np.diff(J4[2:])), (xb - xa)*mN/(b - a)
TT, pbar = strong(E4, 1e-5)
print('T', TT, ' pbar/P', pbar/P)
# (5) 強い電場の極限の比例定数
E5 = 25*Ec
T5, pb5 = strong(E5, 2e-6)
k5 = pb5/(P*Ec/E5); print('比例定数（数値）', k5)
assert abs(k5 - 1/3) < 0.02
bval = 6.6e-34*8.0e11/(1.6e-19*3.3e5)
e, E, b, h, m, tt, n, Ecs, Ps, Ts = sp.symbols('e E b h m tau n E_c P T', positive=True)
check(__file__, [('1', 't_1', t1), ('1', 'f_B', fB), ('2', 'ℓ', width), ('2', '平均の速度', vbar),
                 ('3', 'E_c', Ec), ('3', 'j', j4),
                 ('4', 'T', TT), ('4', 'p̄', pbar), ('4', 'p̄/P', round(pbar/P, 2)),  # 有効数字2桁の答えなので丸めて比べる
                 ('5', '比例定数', sp.Rational(1, 3)), ('5', 'b', bval)],
      vals={e: eN, E: E4, b: bN, h: hN, m: mN, tt: tau, n: nN, Ecs: Ec, Ps: P, Ts: TT}, tol=6e-3)

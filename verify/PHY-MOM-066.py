# 新作（2026-12-31）：輪の中のパックとの繰り返し衝突（イベント駆動で位置・時刻を追う）
import numpy as np
def sim(m, M, R, V0, e, N):
    x, X, v, V, t = 0.0, 0.0, 0.0, V0, 0.0
    times, heat, rec = [], [], []
    KE0 = 0.5*M*V0**2
    for n in range(N):
        rel = v - V; d = x - X
        # 次に |d + rel*s| = R となる s>0
        s = ((R if rel > 0 else -R) - d)/rel
        t += s; x += v*s; X += V*s
        # 衝突（法線は x 方向）
        vn = (m*v + M*V + M*e*(V - v))/(m+M); Vn = (m*v + M*V + m*e*(v - V))/(m+M)
        v, V = vn, Vn
        times.append(t); heat.append(KE0 - 0.5*m*v**2 - 0.5*M*V**2); rec.append((v, V))
    return np.array(times), np.array(heat), rec
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cases = [(0.3, 1.1, 0.2, 0.7, 0.6, 3), (1.4, 0.5, 0.15, 1.3, 0.35, 5)]
S = {c[0]: sim(*c[:5], 25) for c in cases}
c_ = lambda V: min(S, key=lambda q: abs(q-V['m']))
n_ = lambda V: int(round(V['n']))
# (5) の回数
T5, _, _ = sim(1.0, 1.0, 0.10, 0.20, 0.50, 30)       # 時刻は m, M によらない
assert np.sum(T5 <= 10) == 3 and np.sum(T5 <= 1000) == 9
check(__file__, [('1', 't_1', lambda V: S[c_(V)][0][0]), ('1', 'v_1', lambda V: S[c_(V)][2][0][0]), ('1', 'V_1', lambda V: S[c_(V)][2][0][1]),
  ('2', 'Δt_n', lambda V: S[c_(V)][0][n_(V)] - S[c_(V)][0][n_(V)-1]),
  ('3', 'Q_n', lambda V: S[c_(V)][1][n_(V)-1]), ('3', 'Q_nの極限', lambda V: S[c_(V)][1][-1]),
  ('4', 't_n', lambda V: S[c_(V)][0][n_(V)-1]),
  ('5', '10 s までの回数', 3), ('5', '1000 s までの回数', 9)],
  vals=[{'m': c[0], 'M': c[1], 'R': c[2], 'V_0': c[3], 'e': c[4], 'n': c[5]} for c in cases], tol=1e-6,
  )

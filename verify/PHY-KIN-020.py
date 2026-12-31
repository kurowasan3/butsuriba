# 花火の破片：向きを一様に（cosθ を一様に）多数とり，各破片の着地時刻を解の公式で求めて，割合・半数の時刻を数える
import numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
N = 400001
u = np.linspace(-1, 1, N)                 # 鉛直成分の cos（球面上で一様＝ cos が一様）
def land_times(H, v, g):
    vy = v*u
    return (vy + np.sqrt(vy**2 + 2*g*H))/g   # H + vy t - g t^2/2 = 0 の正の解
def frac(H, v, g, t): return np.mean(land_times(H, v, g) <= t)
def median(H, v, g): return np.median(land_times(H, v, g))
H, v, g = 29.4, 24.5, 9.8
lt = land_times(H, v, g); t1, t2 = lt.min(), lt.max(); print(t1, t2, frac(H, v, g, 3.0), median(H, v, g))
# 半数の時刻に着いているのは下向き（u<0）の破片
th = median(H, v, g); assert np.all(lt[u < -1e-3] < th + 1e-6) and np.all(lt[u > 1e-3] > th - 1e-6)
# (1) 球面：ランダムな向きで時刻 t の位置が中心 (0, H-gt^2/2) から距離 vt
rng = np.random.default_rng(1); d = rng.normal(size=(50, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
t = 0.8; pos = v*t*d + np.array([0, 0, H - g*t*t/2]); assert np.allclose(np.linalg.norm(pos - [0, 0, H - g*t*t/2], axis=1), v*t)
sets = [{'H': 29.4, 'v': 24.5, 'g': 9.8, 't': 3.0}, {'H': 50.0, 'v': 10.0, 'g': 9.8, 't': 3.5}]
check(__file__, [
 ('1', '中心の高さ', lambda s: s['H'] - s['g']*s['t']**2/2), ('1', '半径', lambda s: s['v']*s['t']),
 ('2', 'Δt', lambda s: np.ptp(land_times(s['H'], s['v'], s['g']))), ('2', 't_1', t1), ('2', 't_2', t2),
 ('3', 'f', lambda s: frac(s['H'], s['v'], s['g'], s['t'])), ('3', 'fの値', frac(H, v, g, 3.0)),
 ('4', 't_h', lambda s: median(s['H'], s['v'], s['g'])), ('4', 't_hの値', median(H, v, g)),
], vals=sets, tol=3e-3)

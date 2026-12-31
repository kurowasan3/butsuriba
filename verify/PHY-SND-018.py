# PHY-SND-018 回転するブザー：有限の距離 L で厳密に到着時刻を解き（L を大きくして近似と比べる），振動数・聞く時間・平均を数値で求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def t_arr(te, R, w, V, L):
    x, y = R * np.cos(w * te), R * np.sin(w * te)
    return te + ((x * x + y * y - 2 * L * x) / (np.hypot(L - x, y) + L)) / V   # P=(L,0) までの厳密な距離から L を引いたもの（共通の L/V は省く）
def f_heard(phi, f0, R, w, V, L=1e7, h=1e-7):
    te = phi / w
    return f0 * 2 * h / (t_arr(te + h, R, w, V, L) - t_arr(te - h, R, w, V, L))
# (1) 最大・最小とその位置
phis = np.linspace(0, 2 * np.pi, 200001)
fs = f_heard(phis, 720.0, 0.85, 20 / 0.85, 340.0)
assert abs(phis[np.argmax(fs)] - 3 * np.pi / 2) < 1e-3 and abs(phis[np.argmin(fs)] - np.pi / 2) < 1e-3
fmax, fmin = fs.max(), fs.min()
assert abs(fmax - 765) < 1e-3 and abs(fmin - 680) < 1e-3
# (2) 逆に解く
Rw = 340 * (fmax - fmin) / (fmax + fmin); f0 = 2 * fmax * fmin / (fmax + fmin)
# (4) 高い音・低い音を聞く時間（到着時刻の差を直接）
R_, w_, V_ = 0.85, 20 / 0.85, 340.0
def durations(R, w, V, L=1e7):
    hi = t_arr(2 * np.pi / w, R, w, V, L) - t_arr(np.pi / w, R, w, V, L)
    lo = t_arr(np.pi / w, R, w, V, L) - t_arr(0.0, R, w, V, L)
    return hi, lo
hi, lo = durations(R_, w_, V_)
# (5) 時間平均：1 回転で受ける波の数／かかる時間
T = 2 * np.pi / w_; te = np.linspace(0, T, 400001); ta = t_arr(te, R_, w_, V_, 1e7)
avg = (720.0 * T) / (ta[-1] - ta[0])
f0s, V, R, w, phi, te_ = sp.symbols('f_0 V R omega phi t_e', positive=True)
sets = [{f0s: 720.0, V: 340.0, R: 0.85, w: 23.0, phi: 0.7, te_: 0.11}, {f0s: 440.0, V: 330.0, R: 1.3, w: 9.0, phi: 4.0, te_: 0.37}]
check(__file__, [('1', '振動数', lambda s: f_heard(s[phi], s[f0s], s[R], s[w], s[V])),
                 ('1', 'f_max', lambda s: f_heard(3 * np.pi / 2, s[f0s], s[R], s[w], s[V])),
                 ('1', 'f_min', lambda s: f_heard(np.pi / 2, s[f0s], s[R], s[w], s[V])),
                 ('2', 'Rω', Rw), ('2', 'f_0', f0),
                 ('3', 'Δt/Δt_e', lambda s: (t_arr(s[te_] + 1e-7, s[R], s[w], s[V], 1e7) - t_arr(s[te_] - 1e-7, s[R], s[w], s[V], 1e7)) / 2e-7),
                 ('4', '高い音の時間', lambda s: durations(s[R], s[w], s[V])[0]), ('4', '低い音の時間', lambda s: durations(s[R], s[w], s[V])[1]),
                 ('4', '差', round(lo - hi, 4)), ('5', '平均の値', (fmax + fmin) / 2), ('5', '時間平均', lambda s: avg / 720.0 * s[f0s])],
      vals=sets, tol=2e-5)

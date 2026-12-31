# PHY-WAV-024 間隔 5λ/2 の2つの波源（数値：2つの円形波を時間で足し合わせ、各点の振幅を調べる）
import sys, pathlib, math
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def wave(P, t, lam, f=1.0, df=0.0, phB=0.0):
    A = np.array([-1.25 * lam, 0]); B = np.array([1.25 * lam, 0]); k = 2 * math.pi / lam
    return (np.sin(2 * math.pi * f * t - k * np.linalg.norm(P - A))
            + np.sin(2 * math.pi * (f + df) * t - phB - k * np.linalg.norm(P - B)))

def amp(P, lam, phB=0.0):
    t = np.linspace(0, 1, 400, endpoint=False)
    return wave(np.asarray(P, float), t, lam, phB=phB).max()

def nodes_on_AB(lam, phB):
    """線分 AB 上で振幅の極小が 0 になる点（格子で探して、最小化で詰める）"""
    xs = np.linspace(-1.25 * lam + 1e-6, 1.25 * lam - 1e-6, 801)
    a = np.array([amp((x, 0), lam, phB) for x in xs])
    out = []
    for i in range(1, len(xs) - 1):
        if a[i] <= a[i - 1] and a[i] <= a[i + 1] and a[i] < 0.1:
            r = minimize_scalar(lambda x: amp((x, 0), lam, phB), bounds=(xs[i - 1], xs[i + 1]), method='bounded', options=dict(xatol=1e-10))
            assert r.fun < 1e-6; out.append(r.x)
    return out

sets = [dict(λ=1.0, Δ=2.0 / 2000, f=2000.0), dict(λ=0.5, Δ=1.5 / 3000, f=3000.0)]     # Δf = Δ × f（Δf ≪ f。節の速さのずれは Δf/f 程度）
# (1) 線分 AB を横切る節の数
n1 = len(nodes_on_AB(1.0, 0.0)); print('節の数', n1)
# (2) x 軸の外側はすべて節。遠方で節になる方向
assert all(amp((x, 0), 1.0) < 1e-9 for x in (1.3, 2.0, 7.7, -3.1))
far = 4000.0; tt = np.linspace(0, 2 * math.pi, 5000, endpoint=False)
af = np.array([amp((far * math.cos(t), far * math.sin(t)), 1.0) for t in tt])
mins = [tt[i] for i in range(len(tt)) if af[i] <= af[i - 1] and af[i] <= af[(i + 1) % len(tt)] and af[i] < 0.05]
cos_far = sorted(set(round(math.cos(t), 2) for t in mins)); print('遠方の節の cosθ', cos_far)
# (3) 逆位相：外側の x 軸上は振幅 2
assert all(amp((x, 0), 1.0, math.pi) > 2 - 1e-3 for x in (1.3, 2.0, 7.7))
# (4) 振動数差：短い時間ごとの包絡（振幅）が最小になる点を追う
def node_pos(lam, f, df, t0, x0):
    t = t0 + np.linspace(0, 1 / f, 200, endpoint=False)
    env = lambda x: wave(np.array([x, 0.0]), t, lam, f, df).max()
    return minimize_scalar(env, bounds=(x0 - lam / 8, x0 + lam / 8), method='bounded', options=dict(xatol=1e-9)).x
def node_speed(lam, f, df):
    x = node_pos(lam, f, df, 0.0, lam / 4)        # t=0 では λ/4 付近に節
    xs = [x]
    for j in range(1, 5):                          # 0.05/Δf ずつ時間を進めて同じ節を追う
        xs.append(node_pos(lam, f, df, j * 0.05 / df, xs[-1]))
    v = np.polyfit(np.arange(5) * 0.05 / df, xs, 1)[0]
    assert v < 0                                    # x の負の向き（A の向き）
    return abs(v)
# (5) 外側の点の振幅の時間変化（うなり）の周期
def beat_period(lam, f, df):
    t = np.linspace(0, 4 / df, 400000, endpoint=False)
    z = wave(np.array([3 * lam, 0.0]), t, lam, f, df)
    sp = np.abs(np.fft.rfft(z**2)); fq = np.fft.rfftfreq(len(t), t[1] - t[0]); sel = (fq > 0) & (fq < f / 2)
    return 1 / fq[sel][sp[sel].argmax()]
check(__file__, [
    ('1', '節線の数', n1),
    ('1', '線分 AB 上の節の x 座標', [lambda s, j=j: nodes_on_AB(s['λ'], 0.0)[j] for j in range(4)]),
    ('2', 'cosθ', cos_far),
    ('3', '線分 AB 上の節の x 座標', [lambda s, j=j: nodes_on_AB(s['λ'], math.pi)[j] for j in range(5)]),
    ('4', '節が動く速さ', lambda s: node_speed(s['λ'], s['f'], s['Δ'] * s['f'])),
    ('5', '時間', lambda s: beat_period(s['λ'], s['f'], s['Δ'] * s['f'])),
], vals=sets, tol=2e-3)

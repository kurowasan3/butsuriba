# PHY-OPT-033 動く鏡の干渉計：光線をベクトルで追って経路の長さを求め，出力の時間変化の振動数を数値で読み取る
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def path2(s, th, psi=0.0, t=None):
    """入射光 d_in=(1,0) が，法線 n（光の当たる側向き）の鏡で反射し，基準面（反射光に垂直，鏡から 1 の距離）まで進む長さ"""
    n = np.array([-np.cos(th), np.sin(th)])            # 入射光と逆向きの成分が cosθ
    tvec = np.array([n[1], -n[0]])                       # 鏡面に平行
    d_in = np.array([1.0, 0.0]); d_out = d_in - 2 * np.dot(d_in, n) * n
    P0 = np.zeros(2) + s * (-n * np.cos(psi) + tvec * np.sin(psi))   # 鏡面上の点（法線の逆向き＝遠ざかる向きに動く）
    # 入射光 y=0 の直線と鏡面の交点
    lam_ = np.dot(P0, n) / np.dot(d_in, n); R = lam_ * d_in
    ref = d_out * 1.0                                    # 基準面上の点（動かす前の反射点から 1 の位置）
    return lam_ + np.dot(ref - R, d_out)
th = 0.6
for s in (1e-3, 2e-3):
    assert abs((path2(s, th) - path2(0, th)) - 2 * s * np.cos(th)) < 1e-12
    assert abs(path2(s, th, psi=0.4) - path2(0, th) - 2 * s * np.cos(0.4) * np.cos(th)) < 1e-12
    assert abs(path2(s, th, psi=np.pi / 2) - path2(0, th)) < 1e-12      # 鏡面に平行な移動は経路を変えない
# 出力の時間変化（光の振動数を小さくした模型で，(E1+E2)^2 を直接平均）
def detect(nu, lam, u, th, fs=0.0, psi=0.0, T=2.0, N=2_000_000):
    t = np.linspace(0, T, N)
    L2 = np.array([path2(u * tt, th, psi) for tt in t[::2000]])
    L2 = np.interp(t, t[::2000], L2)
    ph = 2 * np.pi * (nu + fs) * t - 2 * np.pi * (nu + fs) * 0 / lam
    E = np.sin(2 * np.pi * (nu + fs) * t) + np.sin(2 * np.pi * nu * t - 2 * np.pi * L2 / lam)
    I = np.convolve(E**2, np.ones(400) / 400, mode='same')[5000:-5000]
    spec = np.abs(np.fft.rfft(I - I.mean())); fr = np.fft.rfftfreq(len(I), t[1] - t[0])
    return fr[np.argmax(spec)]
F = detect(nu=1.0e5, lam=1.0, u=3.0, th=0.5)
assert abs(F - 2 * 3.0 * np.cos(0.5)) < 1.0
F4 = detect(nu=1.0e5, lam=1.0, u=-3.0, th=0.5, fs=20.0)
assert abs(F4 - (20 - 6 * np.cos(0.5))) < 1.0
E0, D, lam, s, u, c, nu, fs, th_, psi = sp.symbols('E_0 Delta lambda s u c nu f_s theta psi', positive=True)
# (1) 時間平均：(sin A + sin B)^2 を A について 1 周期平均
A = sp.symbols('A')
I1 = sp.simplify(sp.integrate(E0**2 * (sp.sin(A) + sp.sin(A - 2 * sp.pi * D / lam))**2, (A, 0, 2 * sp.pi)) / (2 * sp.pi))
# (3) 2 段階のドップラー効果（光源・観測者の式）を u/c の 1 次まで
nu1 = nu * (c - u * sp.cos(th_)) / c
nu2 = nu1 * c / (c + u * sp.cos(th_))
nu2_1 = sp.series(nu2.subs(u, sp.Symbol('k') * u), sp.Symbol('k'), 0, 2).removeO().subs(sp.Symbol('k'), 1)
# (4) 数値
u4 = 6.3e-7 * abs(1.55e5 - 2.00e5) / (2 * np.cos(np.pi / 4))
sets = [{E0: 1.3, D: 0.37, lam: 0.9, s: 0.2, u: 0.7, c: 50.0, nu: 2.0, fs: 3.0, th_: 0.6, psi: 0.3},
        {E0: 0.6, D: 1.21, lam: 1.7, s: 0.05, u: 0.2, c: 30.0, nu: 5.0, fs: 1.0, th_: 1.1, psi: 1.0}]
check(__file__, [('1', 'I', I1), ('1', 'Δ の変化', lam),
                 ('2', '経路 2 の長さの増加', lambda v: path2(v[s], v[th_]) - path2(0, v[th_])), ('2', 'F', 2 * u * sp.cos(th_) / lam),
                 ('3', 'ν′', nu2_1), ('4', 'F′', (fs + nu - nu2_1).subs(nu, c / lam)), ('4', '速さ', float(f'{u4:.2g}')),
                 ('5', '振動数', lambda v: v[fs] + (path2(v[u], v[th_], v[psi]) - path2(0, v[th_])) / v[lam])],
      vals=sets, tol=2e-3)

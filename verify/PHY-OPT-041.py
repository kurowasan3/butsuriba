# PHY-OPT-041 結晶板つきヤングの実験：ジョーンズ・ベクトル（x, y 成分の複素振幅）を厳密な距離で足し合わせ，縞を数値で調べる
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np, sympy as sp
from anscheck import check
def screen(lam, s, L, t, nx, ny, g, plate=True, pol=None, u=None):
    if u is None: u = np.linspace(-6 * lam * L / s, 6 * lam * L / s, 120001)
    k = 2 * np.pi / lam
    r1 = np.sqrt(L**2 + (u - s / 2)**2); r2 = np.sqrt(L**2 + (u + s / 2)**2)     # S1 は u>0 の側
    J = np.array([np.cos(g), np.sin(g)], dtype=complex)
    J2 = J * (np.exp(1j * k * np.array([nx - 1, ny - 1]) * t) if plate else 1)
    E = J[:, None] * np.exp(1j * k * r1) + J2[:, None] * np.exp(1j * k * r2)
    if pol is not None:
        p = np.array([np.cos(pol), np.sin(pol)]); E = (p[:, None] * (p @ E))
    return u, np.sum(np.abs(E)**2, axis=0)
def vis(I): return (I.max() - I.min()) / (I.max() + I.min())
def peak_near(u, I, center):
    pk = u[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]
    return pk[np.argmin(np.abs(pk - center))]
lam_, s_, L_, t_, nx_, ny_ = 6.0e-7, 2.0e-4, 1.0, 3.0e-6, 1.50, 1.55
u, I = screen(lam_, s_, L_, t_, nx_, ny_, 0.3, plate=False)
pk = u[1:-1][(I[1:-1] > I[:-2]) & (I[1:-1] >= I[2:])]
assert abs(np.mean(np.diff(pk)) - lam_ * L_ / s_) < 1e-6 * lam_ * L_ / s_ * 1e3
for g in (0.0, 0.7, 1.4):
    assert abs(screen(lam_, s_, L_, t_, nx_, ny_, g, plate=False)[1].max() - 4) < 1e-6     # γ によらない
# (2) x だけ / y だけの縞の移動：γ=0, π/2
def shift(nx, ny, g):
    u, I = screen(lam_, s_, L_, t_, nx, ny, g)
    c = -(nx - 1 if g == 0 else ny - 1) * t_ * L_ / s_
    return -peak_near(u, I, c)
assert abs(shift(nx_, ny_, 0) - (nx_ - 1) * t_ * L_ / s_) < 1e-6
assert abs(shift(nx_, ny_, np.pi / 2) - (ny_ - 1) * t_ * L_ / s_) < 1e-6
# (3)(4) はっきりさ
assert abs(vis(screen(lam_, s_, L_, t_, nx_, ny_, np.pi / 4)[1]) - abs(np.cos(np.pi * (ny_ - nx_) * t_ / lam_))) < 1e-4
tq = lam_ / 4 / (ny_ - nx_); th = lam_ / 2 / (ny_ - nx_)
assert abs(vis(screen(lam_, s_, L_, tq, nx_, ny_, np.pi / 4)[1]) - 1 / np.sqrt(2)) < 1e-4
for g in (0.2, 0.6, 1.0):
    assert abs(vis(screen(lam_, s_, L_, th, nx_, ny_, g)[1]) - abs(np.cos(2 * g))) < 1e-4
assert vis(screen(lam_, s_, L_, th, nx_, ny_, np.pi / 4)[1]) < 1e-4
# (5)(b) x の偏光板：V=1，結晶板なしの縞を Δu_x ずらした形（形を直接比べる）
tb = th
def shifted5(lam, s, L, t, nx, ny):
    d = (nx - 1) * t * L / s
    u = np.linspace(-3 * lam * L / s, 3 * lam * L / s, 2001)
    Ib = screen(lam, s, L, t, nx, ny, np.pi / 4, pol=0.0, u=u - d)[1]
    I0 = screen(lam, s, L, t, nx, ny, np.pi / 4, plate=False, pol=0.0, u=u)[1]
    assert np.max(np.abs(Ib - I0)) < 5e-2 * I0.max()
    return d
u, I = screen(lam_, s_, L_, tb, nx_, ny_, np.pi / 4, pol=0.0)
assert abs(vis(I) - 1) < 1e-4
shifted5(lam_, s_, L_, tb, nx_, ny_)
# (5)(c) 入射と同じ向きの偏光板：縞なし
assert vis(screen(lam_, s_, L_, tb, nx_, ny_, np.pi / 4, pol=np.pi / 4)[1]) < 1e-4
lam, s, L, t, nx, ny, g = sp.symbols('lambda s L t n_x n_y gamma', positive=True)
sets = [{lam: 6e-7, s: 2e-4, L: 1.0, t: 3e-6, nx: 1.5, ny: 1.55, g: 0.3}, {lam: 5e-7, s: 3e-4, L: 1.5, t: 2e-6, nx: 1.6, ny: 1.7, g: 1.2}]
def V3(v):
    return vis(screen(v[lam], v[s], v[L], v[t], v[nx], v[ny], np.pi / 4)[1])
def V4(v):
    return vis(screen(v[lam], v[s], v[L], v[lam] / 2 / (v[ny] - v[nx]), v[nx], v[ny], v[g])[1])
def shx(v):
    u, I = screen(v[lam], v[s], v[L], v[t], v[nx], v[ny], 0.0); return -peak_near(u, I, -(v[nx] - 1) * v[t] * v[L] / v[s])
def shy(v):
    u, I = screen(v[lam], v[s], v[L], v[t], v[nx], v[ny], np.pi / 2); return -peak_near(u, I, -(v[ny] - 1) * v[t] * v[L] / v[s])
def near5(v):
    return shifted5(v[lam], v[s], v[L], v[t], v[nx], v[ny])
check(__file__, [('1', '間隔', lam * L / s), ('2', 'Δu_x', shx), ('2', 'Δu_y', shy), ('3', 'V', V3), ('3', '4 分の 1 波長板の V', 1 / np.sqrt(2)),
                 ('4', 'V', V4), ('4', 'γ', sp.pi / 4), ('5', 'V', vis(screen(lam_, s_, L_, tb, nx_, ny_, np.pi / 4, pol=0.0)[1])), ('5', 'ずれ', near5)],
      vals=sets, tol=3e-3)

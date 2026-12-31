# PHY-NEW-026 ベルトから台へ乗り移る箱：摩擦の状態（ベルトと一緒／滑り）を判定しながら運動方程式を時間で刻んで解く
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(mu, mub, L, g, u, M=1.0, mu0=None, dt=2e-6):
    mu0 = mu if mu0 is None else mu0
    x = 0.0; v = u; t = 0.0; t_slip = x1 = None
    while True:
        Nt, Nb = M * g * x / L, M * g * (L - x) / L
        if t_slip is None:                       # ベルトと一緒：必要な静止摩擦力と最大値を比べる
            if mu * Nt <= mub * Nb:
                x += u * dt; t += dt; continue
            t_slip, x1 = t, x
        a = (mub * Nb - mu * Nt) / M             # 箱はベルトより遅い → ベルトの動摩擦は前向き
        v_new = v + a * dt
        if v_new <= 0:                           # 止まった
            x += v * dt / 2; t += dt * v / (v - v_new)
            break
        x += (v + v_new) / 2 * dt; v = v_new; t += dt
    stays = mub * M * g * (L - x) / L <= mu0 * M * g * x / L       # 止まった後のつり合い
    return dict(x1=x1, x2=x, t2=t - t_slip, stays=stays)

def omega(mu, mub, L, g):     # 滑り出した後の a(x) の傾きから（数値微分）
    f = lambda x: (mub * g * (L - x) / L - mu * g * x / L)
    return math.sqrt(-(f(0.6 * L) - f(0.4 * L)) / (0.2 * L))

R = run(0.30, 0.10, 0.98, 9.8, 0.51); print(R)
assert R['stays']
P = 0.10 * 2.0 * 9.8 * (0.98 - R['x2']) / 0.98 * 0.51
vals = [{'μ': 0.3, 'μ_b': 0.1, 'L': 0.98, 'g': 9.8, 'u': 0.51}, {'μ': 0.25, 'μ_b': 0.2, 'L': 1.5, 'g': 9.8, 'u': 0.3}]
cache = {}
def r(s):
    k = tuple(sorted(s.items()))
    if k not in cache: cache[k] = run(s['μ'], s['μ_b'], s['L'], s['g'], s['u'])
    return cache[k]
check(__file__, [
    ('1', 'x_1', lambda s: r(s)['x1']), ('1', 'x_1 の値', R['x1']),
    ('2', 'ω', lambda s: omega(s['μ'], s['μ_b'], s['L'], s['g'])), ('2', 'ω の値', omega(0.3, 0.1, 0.98, 9.8)),
    ('3', 'x_2', lambda s: r(s)['x2']), ('3', 't_2', lambda s: r(s)['t2']),
    ('3', 'x_2 の値', round(R['x2'], 2)), ('3', 't_2 の値', round(R['t2'], 2)),
    ('4', 'P', round(P, 2)),
], vals=[dict(s, x_1=r(s)['x1'], ω=omega(s['μ'], s['μ_b'], s['L'], s['g'])) for s in vals], tol=2e-4)

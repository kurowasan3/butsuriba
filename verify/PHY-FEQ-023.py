# PHY-FEQ-023 水を満たした袋の断面：膜の形を数値積分（dφ/ds = ρ g y / T）して，高さ・鉛直点・曲率半径を張力から求める
import sys, pathlib, math
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def shape(T, rho, g):
    """平らな上面から出発（y は上面からの深さ，φ は膜の向きの回転角）．φ=π/2 と φ=π での y を返す"""
    k = math.sqrt(rho * g / T); y0 = 1e-9
    f = lambda s, u: [math.cos(u[2]), math.sin(u[2]), rho * g * u[1] / T]
    ev = lambda target: (lambda s, u: u[2] - target)
    e1, e2 = ev(math.pi / 2), ev(math.pi); e2.terminal = True
    r = solve_ivp(f, [0, 100], [0, y0, k * y0], events=[e1, e2], rtol=1e-11, atol=1e-14, max_step=0.01)
    return r.y_events[0][0][1], r.y_events[1][0][1]

def from_h(h, rho, g):
    """高さ h になる張力を二分法で探す（つり合いの式は使わない）"""
    lo, hi = 1e-3, 1e3
    for _ in range(80):
        T = math.sqrt(lo * hi)
        if shape(T, rho, g)[1] < h: lo = T
        else: hi = T
    return T

sets = [dict(h=0.06, ρ=1000.0, g=9.8), dict(h=0.11, ρ=800.0, g=9.8)]
cache = {}
def T_of(s):
    key = (s['h'], s['ρ']); cache.setdefault(key, from_h(s['h'], s['ρ'], s['g'])); return cache[key]
def y1(s): return shape(T_of(s), s['ρ'], s['g'])[0]
print('T(6cm) =', T_of(sets[0]), ' y1/h =', y1(sets[0]) / 0.06)
# (1) P=T/r：小さな弧の両端の張力の合力 2T sin(Δθ/2) を弧の長さ rΔθ で割った値（Δθ→0）
import sympy as sp
_th=sp.symbols('th',positive=True)
assert sp.limit(2*sp.sin(_th/2)/_th,_th,0)==1
check(__file__, [
    ('1', 'P', lambda s: s['T'] / s['r']),
    ('2', 'T', T_of),
    ('2', 'T の値', T_of(sets[0])),
    ('3', 'y_1', y1),
    ('3', 'r_1', lambda s: T_of(s) / (s['ρ'] * s['g'] * y1(s))),
    ('4', 'r_2', lambda s: T_of(s) / (s['ρ'] * s['g'] * shape(T_of(s), s['ρ'], s['g'])[1])),
    ('5', '張力の倍率', from_h(0.09, 1000, 9.8) / from_h(0.06, 1000, 9.8)),
], vals=[dict(s, T=3.0, r=0.2) for s in sets], tol=6e-3)

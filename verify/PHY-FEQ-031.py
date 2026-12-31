# PHY-FEQ-031 くさび形の板の間の水：細い部分ごとのエネルギーを数値で最小化し，体積・エネルギー比・上端に達する範囲を求める
import sys, pathlib
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.integrate import quad
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def h_min(x, s):
    U = lambda h: -2 * s['γ'] * h + 0.5 * s['ρ'] * s['g'] * s['α'] * x * h * h     # Δx あたり
    return minimize_scalar(U, bounds=(0, 1e3), method='bounded', options=dict(xatol=1e-12)).x

def volume(s):
    return quad(lambda x: s['α'] * x * h_min(x, s), s['a'], s['b'], limit=200)[0]

def ratio(s, x=0.03):
    h = h_min(x, s); return 0.5 * s['ρ'] * s['g'] * s['α'] * x * h * h / (2 * s['γ'] * h)

def x_top(s):   # h_min(x) = H となる x（h は x の減少関数）
    lo, hi = 1e-6, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if h_min(mid, s) > s['H']: lo = mid
        else: hi = mid
    return lo

base = {'γ': 0.072, 'ρ': 1000.0, 'g': 9.8, 'α': 0.01, 'H': 0.10}
vals = [dict(base, x=0.02, a=0.01, b=0.06), {'γ': 0.05, 'ρ': 800.0, 'g': 9.8, 'α': 0.03, 'H': 0.05, 'x': 0.013, 'a': 0.004, 'b': 0.02}]
print('h(2cm)=', h_min(0.02, base), ' x_top=', x_top(base))
check(__file__, [
    ('1', 'h', lambda s: h_min(s['x'], s)),
    ('2', 'h の値', round(h_min(0.02, base) * 100, 1)),
    ('3', 'V', volume),
    ('4', '比', ratio),
    ('5', 'x', x_top),
    ('5', 'x の値', round(x_top(base) * 100, 1)),
], vals=vals, tol=1e-5)

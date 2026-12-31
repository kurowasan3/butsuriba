# 天びんと浮力：近似を使わず，皿にかかる力（重力−浮力）のつり合いを数値で解いて m_w を求め，差をとる
import numpy as np
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
g = 9.8
def mw(m, rs, rw, ra):
    return brentq(lambda x: (m*g - ra*m/rs*g) - (x*g - ra*x/rw*g), 0, 10*m)
rho = lambda p, T: 1.20*(p/1.00e5)*(290/T)
m, rs, rw = 1.0, 500.0, 8000.0
d2 = (mw(m, rs, rw, rho(0.96e5, 290)) - mw(m, rs, rw, rho(1.00e5, 290)))*1000   # g
T3 = brentq(lambda T: mw(m, rs, rw, rho(1.00e5, T)) - mw(m, rs, rw, rho(0.96e5, 290)), 290, 400); dT = T3 - 290
r4 = brentq(lambda r: (mw(1.0, r, rw, 1.16) - mw(1.0, r, rw, 1.20))*1000 - 0.095, 100, 7000)
print(d2, dT, r4)
# (5) 密度が等しければ変わらない
assert abs(mw(1.0, rw, rw, 1.1) - mw(1.0, rw, rw, 1.3)) < 1e-12
sets = [{'m': 1.3, 'ρ_s': 600, 'ρ_w': 8000, 'ρ_a': 1.2}, {'m': 0.4, 'ρ_s': 2.0, 'ρ_w': 5.0, 'ρ_a': 0.7}]
check(__file__, [('1', 'm_w', lambda s: mw(s['m'], s['ρ_s'], s['ρ_w'], s['ρ_a'])), ('2', 'Δm_w', d2), ('3', 'ΔT', dT), ('4', 'ρ_s', r4)], vals=sets, tol=1e-2)

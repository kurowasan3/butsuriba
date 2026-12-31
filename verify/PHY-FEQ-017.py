# 水銀気圧計：管と中の水銀を一つの系として（下端の開口で受ける力・水銀柱の重さ）F を求め，
# 空気が入った場合はボイルの法則と水銀柱のつり合いを数値で解いて有限差分で ΔF を求める
import numpy as np
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def column(p0, rho, g, top_air=None, Ltot=None):
    # top_air=(pa_ref*L_ref) を与えると空気あり：管の水面上の長さ Ltot 一定
    if top_air is None: return p0/(rho*g)
    C = top_air
    return brentq(lambda h: p0 - C/(Ltot - h) - rho*g*h, 0, Ltot*(1 - 1e-12))
def F_system(M, g, p0, rho, A, depth=0.1, **kw):
    h = column(p0, rho, g, **kw)
    # 系＝管＋管内の水銀（水銀面より上 h と下 depth）。下端の開口で受ける上向きの力 (p0+rho g depth)A，
    # 上端の外側を押す大気 p0 A，管内上端の気体の力は系の内部（管と水銀の間ではなく気体は系外：上向き pa A を管の内側に，下向き pa A を水銀面に→打ち消す）
    return M*g + rho*A*(h + depth)*g + p0*A - (p0 + rho*g*depth)*A
rho, p0, g, M, A = 1.36e4, 1.00e5, 9.8, 0.20, 1.0e-4
h = column(p0, rho, g); Fn = F_system(M, g, p0, rho, A)
cos_c = h/0.90
dh = column(p0 - 2.0e3, rho, g) - h; dF = F_system(M, g, p0 - 2.0e3, rho, A) - Fn
print(h, Fn, cos_c, dh, dF)
def dF_air(s):
    Lp, pa, rr, gg, AA, d = s['L'], s['p_a'], s['ρ'], s['g'], s['A'], s['δ']
    hp = 0.5; P0 = pa + rr*gg*hp; Ltot = Lp + hp; C = pa*Lp
    eps = 1e-6*P0
    f = lambda P: F_system(0.0, gg, P, rr, AA, top_air=C, Ltot=Ltot)
    return (f(P0 + eps) - f(P0 - eps))/(2*eps)*d
sets = [{'M': 0.3, 'g': 9.8, 'p_0': 1.0e5, 'ρ': 1.36e4, 'A': 1e-4, 'L': 0.1, 'p_a': 5e3, 'δ': 100.0}, {'M': 1.1, 'g': 3.0, 'p_0': 7.0, 'ρ': 2.0, 'A': 0.5, 'L': 0.4, 'p_a': 2.0, 'δ': 0.01}]
check(__file__, [('1', 'h', lambda s: column(s['p_0'], s['ρ'], s['g'])), ('1', 'hの値', h*100),
                 ('2', 'F', lambda s: F_system(s['M'], s['g'], s['p_0'], s['ρ'], s['A'])), ('2', 'Fの値', Fn),
                 ('3', 'cosθ_c', cos_c), ('4', 'Δh', dh*100), ('4', 'ΔF', dF),
                 ('5', 'ΔF', dF_air)], vals=sets, tol=5e-3)

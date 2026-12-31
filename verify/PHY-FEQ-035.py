# PHY-FEQ-035 ちょうつがいの棒：位置エネルギー（重力＋浮力の位置エネルギー）を角度について数値で最小化して傾きを求める
import sys, pathlib, math
from scipy.optimize import minimize_scalar
from scipy.integrate import quad
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def U(th, l, k, h, rho=1.0, S=1.0, g=1.0):
    """棒の位置エネルギー：重力 + 浮力の位置エネルギー（高さ z の微小部分に −ρ S g min(z, h) dr，液面より上では浮力 0）"""
    c = math.cos(th)
    Ug = k * rho * S * l * g * (l / 2) * c
    Ub = -quad(lambda r: rho * S * g * min(r * c, h), 0, l, points=[min(l, h / c) if c > 0 else l], limit=200)[0]
    return Ug + Ub

def theta_eq(l, k, h):
    r = minimize_scalar(lambda t: U(t, l, k, h), bounds=(0.0, math.pi / 2 - 1e-6), method='bounded', options=dict(xatol=1e-12))
    return r.x

def hinge(l, k, h, m=1.0, g=1.0):
    th = theta_eq(l, k, h); s = min(l, h / math.cos(th))
    rho_S = m / (k * l)                       # m = kρSl
    return rho_S * s * g - m * g              # 浮力 − 重力（ちょうつがいが下向きに引く力）

th = theta_eq(1.0, 0.64, 0.40); print('θ =', math.degrees(th), ' F/mg =', hinge(1, 0.64, 0.4), hinge(1, 0.64, 0.9))
# (4) 鉛直になる深さ：θ_eq が 0 になる最小の h（二分法）
def h1(l, k):
    lo, hi = 0.01 * l, l
    for _ in range(60):
        mid = (lo + hi) / 2
        if theta_eq(l, k, mid) > 1e-4: lo = mid
        else: hi = mid
    return hi
# (5) 鉛直の安定：h>h1 なら θ=0 が最小
assert theta_eq(1.0, 0.64, 0.85) < 1e-4 and theta_eq(1.0, 0.64, 0.75) > 0.1
vals = [{'l': 1.0, 'k': 0.5, 'h': 0.3, 'm': 1.0, 'g': 1.0}, {'l': 2.0, 'k': 0.3, 'h': 0.5, 'm': 2.0, 'g': 9.8}]
check(__file__, [
    ('1', 's', lambda s: s['h'] / math.cos(theta_eq(s['l'], s['k'], s['h']))),
    ('2', 'cosθ', lambda s: math.cos(theta_eq(s['l'], s['k'], s['h']))),
    ('2', 'θ', round(math.degrees(th), 3)),
    ('3', 'F', lambda s: hinge(s['l'], s['k'], s['h'], s['m'], s['g'])),
    ('4', 'h_1', lambda s: h1(s['l'], s['k'])),
    ('4', 'mg の何倍か', round(hinge(1, 0.64, 0.9), 2)),
], vals=vals, tol=2e-4)

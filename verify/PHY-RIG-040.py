# PHY-RIG-040：棒を細かく分けて各部分の重力・浮力の軸 A のまわりのモーメントを足し合わせ，つり合いの角を数値的に求める
import numpy as np
from scipy.optimize import brentq
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

n = 20000
def torque(th, L, M, h, rhoSL, g=9.8):
    s = (np.arange(n) + 0.5)*L/n; ds = L/n
    depth = s*np.sin(th) - h                                  # 液面より下なら正
    dm = M/L*ds; db = rhoSL*M/L*ds*(depth > 0)                # 各部分の質量と押しのける液体の質量（rhoSL は ρSL/M）
    arm = s*np.cos(th)
    tq = np.sum((dm - db)*g*arm) + M/4*g*L*np.cos(th)          # 棒を下げる向きを正
    return tq
def submerged(th, L, h): return max(0.0, L - h/np.sin(th))
def tilt(L, M, h, k):
    f = lambda th: torque(th, L, M, h, k)
    ths = np.linspace(0.02, np.pi/2 - 1e-6, 400); v = [f(t) for t in ths]
    i = next(j for j in range(len(ths)-1) if v[j] > 0 > v[j+1])          # 下げる向き→上げる向きに変わる（安定）
    return brentq(f, ths[i], ths[i+1], xtol=1e-14)
def axis_force(th, L, M, h, k, g=9.8): return (M + M/4)*g - k*M*g*submerged(th, L, h)/L
V = [dict(L=1.2, M=0.8, g=9.8, h=0.3), dict(L=0.7, M=2.3, g=9.8, h=0.1)]
R = {}
for v in V:
    th = tilt(v['L'], v['M'], v['h'], 2.0)
    R[v['L']] = (th, submerged(th, v['L'], v['h']), axis_force(th, v['L'], v['M'], v['h'], 2.0))
# (4) 安定性：鉛直から少し傾けたときのモーメントの向き
def vert_stable(L, M, h, k=2.0):
    d = 1e-3; return torque(np.pi/2 - d, L, M, h, k) > 0      # 正なら鉛直へもどす向き（θ を大きくする向き）
assert not vert_stable(1.0, 1.0, 0.4) and vert_stable(1.0, 1.0, 0.6)
# (3) 鉛直のときの軸の力（h ≥ L/2）
Vv = [dict(L=1.2, M=0.8, g=9.8, h=0.75), dict(L=0.7, M=2.3, g=9.8, h=0.5)]
# (5) ρ'SL = 3M：沈む長さと h の上限（傾いた解が消える h）
def x5(v):
    th = tilt(v['L'], v['M'], v['h'], 3.0); return submerged(th, v['L'], v['h'])
def hmax5(L, M=1.0, k=3.0):
    ok = lambda h: (lambda th: th < np.pi/2 - 1e-3)(tilt(L, M, h, k))
    lo, hi = 0.05*L, 0.95*L
    for _ in range(40):
        mid = (lo+hi)/2
        try: good = ok(mid)
        except StopIteration: good = False
        lo, hi = (mid, hi) if good else (lo, mid)
    return lo
check(__file__, [
    ('1', 'x', lambda v: R[v['L']][1]), ('2', '力の大きさ', lambda v: R[v['L']][2]),
    ('3', 'sinθ', lambda v: np.sin(R[v['L']][0])), ('3', 'hの上限', lambda v: hmax5(v['L'], k=2.0)),
    ('5', "x'", x5), ('5', 'hの上限', lambda v: hmax5(v['L'])),
], vals=V, tol=3e-3, skip={('3', '力の大きさ'): '下で鉛直のときの値の組（h ≥ L/2）で別に照合'})
check(__file__, [('3', '力の大きさ', lambda v: axis_force(np.pi/2, v['L'], v['M'], v['h'], 2.0))], vals=Vv, tol=1e-9,
      skip={('1', 'x'): '上で照合', ('2', '力の大きさ'): '上で照合', ('3', 'sinθ'): '上で照合', ('3', 'hの上限'): '上で照合', ('5', "x'"): '上で照合', ('5', 'hの上限'): '上で照合'})

# 斜面上の氷河：直方体の要素に働く力（重力・上下流の断面の静水圧的な圧力分布・底面の力）をベクトルで足し合わせてつり合いを解き，
# 滑り出す水位を二分法で求める
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def base_forces(ri, g, H, al, ell=3.0):
    # 斜面方向 s（下向き）と法線 n（上向き）。断面の圧力は深さ方向に ri g (H-z) cos(al) の分布（上流・下流で同じ）
    W = ri*g*H*ell
    Fup = quad(lambda z: ri*g*(H - z)*np.cos(al), 0, H)[0]   # 上流側断面から +s 向き
    Fdn = -quad(lambda z: ri*g*(H - z)*np.cos(al), 0, H)[0]  # 下流側断面から -s 向き
    Fs = W*np.sin(al) + Fup + Fdn                            # 底面が支えるべき s 成分
    Fn = W*np.cos(al)
    return Fs/ell, Fn/ell
def slide_hw(ri, rw, g, H, al, mu):
    tb, sg = base_forces(ri, g, H, al)
    return brentq(lambda hw: mu*(sg - rw*g*hw) - tb, 0, 2*H)
ri, rw, g, al = 900.0, 1000.0, 9.8, np.arcsin(0.050)
Hc = brentq(lambda H: base_forces(ri, g, H, al)[0] - 88e3, 1, 1000)
hw = slide_hw(ri, rw, g, 150.0, np.arccos(1.0) if False else al, 0.45)
print(Hc, hw)
# 厚さによらない
assert abs(slide_hw(ri, rw, g, 300.0, al, 0.45)/300 - hw/150) < 1e-9
sets = [{'ρ_i': 900, 'ρ_w': 1000, 'g': 9.8, 'H': 150, 'α': 0.3, 'μ': 0.6}, {'ρ_i': 2.0, 'ρ_w': 3.0, 'g': 1.7, 'H': 2.0, 'α': 0.1, 'μ': 0.9}]
check(__file__, [('1', 'τ_b', lambda s: base_forces(s['ρ_i'], s['g'], s['H'], s['α'])[0]), ('1', 'σ', lambda s: base_forces(s['ρ_i'], s['g'], s['H'], s['α'])[1]),
                 ('2', 'H_c', Hc), ('3', 'h_w', hw),
                 ('4', 'h_w/H', lambda s: slide_hw(s['ρ_i'], s['ρ_w'], s['g'], s['H'], s['α'], s['μ'])/s['H'])], vals=sets, tol=5e-3)

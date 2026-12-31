# 自転する星の Hα 線の幅：星の表面の点を細かくとり，各点の視線方向の速度から波長を出して「観測」し，答えの式で元の値に戻るかを見る
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def observe(r, P, V, th, l0, c):
    """自転軸が視線と角 th をなす星。視線は -x 向き（観測者は +x のはるか遠方，遠ざかる向きが -x）"""
    w = 2*np.pi/P
    a, b = np.meshgrid(np.linspace(0, np.pi, 721), np.linspace(0, 2*np.pi, 1441))   # 極角・方位角
    pos = r*np.stack([np.sin(a)*np.cos(b), np.sin(a)*np.sin(b), np.cos(a)])            # 自転軸が z
    vel = np.cross([0, 0, w], pos, axis=0)
    los = np.array([np.sin(th), 0, np.cos(th)])                                        # 観測者の向き（軸と角 th）
    vis = np.tensordot(los, pos, 1) > 0                                                # 観測者から見える半球
    wr = -np.tensordot(los, vel, 1)[vis] + V                                           # 遠ざかる向きを正
    lam = l0*(1 + wr/c)
    return lam.min(), lam.max()

h_, c_, E0_ = 1.3, 2.9e3, 0.7
l0 = sp.Rational(1)/sp.Rational(1)   # 準位から：hc/λ0 = E3 - E2
lam0 = float(h_*c_/(-E0_/9 + E0_/4))
G_ = 0.37
for (r, P, V, th) in [(2.1, 5.3, 0.8, np.pi/2), (0.7, 1.9, -0.3, np.pi/2), (1.6, 3.1, 1.2, 0.6)]:
    l1, l2 = observe(r, P, V, th, lam0, c_)
    v_true = 2*np.pi*r/P
    Vm = c_*(l1 + l2 - 2*lam0)/(2*lam0); vm = c_*(l2 - l1)/(2*lam0)
    rm = c_*P*(l2 - l1)/(4*np.pi*lam0)
    Mmin = c_**3*P*(l2 - l1)**3/(16*np.pi*G_*lam0**3)
    assert abs(Vm - V) < 1e-6*c_*1e-2 + 1e-4, (Vm, V)
    assert abs(rm/(r*np.sin(th)) - 1) < 1e-4, (rm, r, th)                              # (5) sin θ 倍
    if abs(th - np.pi/2) < 1e-12:
        assert abs(vm/v_true - 1) < 1e-4
        assert abs(np.sqrt(G_*Mmin/r)/v_true - 1) < 1e-4                               # M=Mmin で表面の円軌道の速さ = 自転の速さ
    print('r', r, '→', rm, ' V', V, '→', Vm)

# 照合：「観測した」λ1, λ2 を文字で与えて，速度・半径・質量の関係を SymPy で組み立て直す
E0, h, c, l1, l2, P, G, l0s, Vs, vs = sp.symbols('E_0 h c λ_1 λ_2 P G λ_0 V v', positive=True)
lam0_s = sp.solve(sp.Eq(h*c/l0s, -E0/9 + E0/4), l0s)[0]
sol = sp.solve([sp.Eq(l1, l0s*(1 + (Vs - vs)/c)), sp.Eq(l2, l0s*(1 + (Vs + vs)/c))], [Vs, vs], dict=True)[0]
r_s = sol[vs]*P/(2*sp.pi)
M = sp.symbols('M'); Mmin = sp.solve(sp.Eq(sol[vs]**2/r_s, G*M/r_s**2), M)[0]
th = sp.symbols('θ')
ratio = (sol[vs]*sp.sin(th))*P/(2*sp.pi) / r_s     # 幅が sin θ 倍になったときの (3) の値 / 真の半径
vals = [{E0: 2.3, h: 0.7, c: 5.1, l1: 1.9, l2: 2.4, P: 3.3, G: 0.8, l0s: 2.1, th: 0.7},
        {E0: 0.9, h: 1.4, c: 3.7, l1: 0.6, l2: 1.1, P: 1.2, G: 2.2, l0s: 0.75, th: 1.2}]
check(__file__, [('1', 'λ_0', lam0_s), ('2', 'V', sol[Vs]), ('2', 'v', sol[vs]), ('3', 'r', r_s),
                 ('4', 'Mの最小値', Mmin), ('5', '倍', ratio)], vals=vals)

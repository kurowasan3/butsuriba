# PHY-MAG-033 検算：ローレンツ力と電場の力で運動方程式を数値積分し，極板を直進する速さ・着地点・跡のとぎれ・運動エネルギーを求める
import sys, pathlib
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def land(q, m, v, Bz, Ex):
    """O を +y 向きに速さ v で出たイオン（電場なし領域）が y=0 に戻る点の x"""
    f = lambda t, s: [s[2], s[3], q/m*(s[3]*Bz), q/m*(-s[2]*Bz)]
    ev = lambda t, s: s[1]; ev.terminal = True; ev.direction = -1
    sol = solve_ivp(f, (0, 100*m/(q*Bz)), [0, 0, 0, v], events=ev, rtol=1e-11, atol=1e-13, first_step=1e-9*m/(q*Bz))
    return sol.y_events[0][0][0]
def straight(q, m, v, Bz, E):
    """極板間（電場は -x 向き E）で x 方向の力が 0 か：q(E_x + v_y B_z) の x 成分"""
    return q*(-E + v*Bz)
qn, mn, Bn, dn, Vn = 1.3, 0.7, 0.9, 0.4, 2.2
vsel = __import__('scipy.optimize', fromlist=['brentq']).brentq(lambda v: straight(qn, mn, v, Bn, Vn/dn), 1e-6, 1e3)
x_num = land(qn, mn, vsel, Bn, 0)
# (3) 数値
B3, d3, V3, x3 = 0.20, 5.0e-3, 240.0, 5.0e-2
qm = 2*V3/(x3*B3**2*d3)               # (2) の関係を数値で確かめてから逆算
assert abs(land(qm, 1.0, V3/(B3*d3), B3, 0) - x3) < 1e-9
e = 1.6e-19; m3 = e/qm
# (4) とぎれ：v_max を V_max/(Bd) として，運動エネルギー（eV）
Vmax = 480.0; vmax = Vmax/(B3*d3); xmax = land(qm, 1.0, vmax, B3, 0)
K_eV = 0.5*m3*vmax**2/e
K2_eV = 0.5*(2*m3)*vmax**2/e        # 電荷 2e・質量 2 倍
qs, ms, Vs, Bs, ds, xs, Vms = sp.symbols('q m V B d x_max V_max', positive=True)
Vms_val = 3.1
xm_val = land(qn, mn, Vms_val/(Bn*dn), Bn, 0)
check(__file__, [('1', 'v', vsel), ('2', 'x', x_num), ('3', 'q/m', qm), ('3', 'm', float(f'{m3:.2g}')),   # 有効数字2桁の答え
                 ('4', 'K_max', 0.5*mn*(Vms_val/(Bn*dn))**2), ('4', 'K_maxの値', K_eV), ('5', 'K_max', K2_eV)],
      vals={qs: qn, ms: mn, Vs: Vn, Bs: Bn, ds: dn, xs: xm_val, Vms: Vms_val}, tol=5e-3)

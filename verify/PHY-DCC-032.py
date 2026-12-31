# PHY-DCC-032 検算：物質を薄い円筒殻に分け，各殻を「抵抗と電気容量の並列（もれのあるコンデンサー）」とみた直列回路で数値計算する
import sys, pathlib, math
import numpy as np, sympy as sp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

a, b, l, eps, k, V = 0.4, 1.3, 2.0, 0.7, 1.9, 1.5
N = 20000
edges = np.linspace(a, b, N + 1); r = (edges[:-1] + edges[1:])/2; dr = np.diff(edges)
dR = k*r*dr/(2*np.pi*r*l)                  # 殻の抵抗 ρ dr/(面積)
dC = 2*np.pi*eps*l*r/dr                    # 殻の電気容量（薄い平板とみる）
I = V/dR.sum()                             # 直流：直列の抵抗だけで決まる
dV = I*dR; E = dV/dr
assert np.ptp(E)/E.mean() < 1e-9           # 電場はどこでも同じ
E0 = E.mean()
w = I/(2*np.pi*r*l)*E                      # j E
Qa = dC[0]*dV[0]                           # 最も内側の殻の極板の電荷 = 円柱の電荷
# S を開いた後：外部電流 0 なので各殻は独立に dR*dC の時定数で放電
tau = dR*dC
t = 0.83
E_t = dV*np.exp(-t/tau)/dr
r_probe = 0.9; Et_probe = np.interp(r_probe, r, E_t)
t_half = tau[0]*math.log(2)
Q_t = dC[0]*dV[0]*np.exp(-t_half/tau[0])
assert abs(Q_t/Qa - 0.5) < 1e-12
R = V/I
Vt = (dV*np.exp(-t/tau)).sum(); Vt2 = (dV*np.exp(-2*t/tau)).sum()
assert abs(Vt2/V - (Vt/V)**2) > 1e-3        # 一つの指数関数ではない
Vs, as_, bs, ls, es, ks, rs, ts = sp.symbols('V a b l epsilon k r t', positive=True)
vals = {Vs: V, as_: a, bs: b, ls: l, es: eps, ks: k, rs: r_probe, ts: t}
check(__file__, [('1', 'E_0', E0), ('1', 'I', I), ('2', 'w', np.interp(r_probe, r, w)), ('2', 'w(a)/w(b)', w[0]/w[-1]),
                 ('3', 'Q_a', Qa), ('4', 'E(r,t)', Et_probe), ('4', 't_1/2', t_half), ('5', 'R C_a', R*Qa/V)],
      vals=vals, tol=2e-3)

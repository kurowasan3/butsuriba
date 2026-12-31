# 沈降平衡：ドリフト（u=m'ω²r/γ）と拡散（D=kT/γ）を含む粒子の流れの式を有限体積法で時間発展させ，
# 定常になった分布の比を (3) の式と比べる．γ を変えても定常分布が同じで，到達時間だけが変わることも確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def evolve(mp, w, r1, r2, kT, gam, N=300, tend=None):
    edges = np.linspace(r1, r2, N + 1); rc = (edges[:-1] + edges[1:]) / 2; h = edges[1] - edges[0]
    D = kT / gam
    def rhs(t, n):
        re = edges[1:-1]; u = mp * w ** 2 * re / gam
        # 指数スキーム（Scharfetter–Gummel）で界面の流束
        Pe = u * h / D
        B = lambda x: np.where(np.abs(x) < 1e-8, 1 - x / 2, x / np.expm1(x))
        J = D / h * (B(-Pe) * n[:-1] - B(Pe) * n[1:])
        dn = np.zeros_like(n); dn[:-1] -= J / h; dn[1:] += J / h
        return dn
    tau = h * h / D * N * N if tend is None else tend
    so = solve_ivp(rhs, [0, tau], np.ones(N), method='BDF', rtol=1e-9, atol=1e-12)
    n = so.y[:, -1]
    return rc, n
# 無次元の検算：m'ω²(r2²-r1²)/(2kT) = log 20 となる値で
mp, w, r1, r2, kT = 1.5375e-23, 1.0e3, 0.03, 0.05, 4.1e-21
rc, n = evolve(mp, w, r1, r2, kT, gam=1.0)
pred = np.exp(mp * w ** 2 * (rc ** 2 - rc[0] ** 2) / (2 * kT))
assert np.max(np.abs(n / n[0] / pred - 1)) < 1e-3
rc2, n2 = evolve(mp, w, r1, r2, kT, gam=7.0)
assert np.max(np.abs(n2 / n2[0] - n / n[0])) < 1e-3     # γ によらない
m4 = 2 * kT * 3.0 / (w ** 2 * (r2 ** 2 - r1 ** 2))   # 問題文の log20=3.0 を使う（厳密な log20=2.996 でも 1.5e-23）
eps = np.expm1(1.5e-23 * 9.8 * 0.020 / kT)
print("m'", m4, ' ε', eps)
# (2) 運動方程式の数値積分（慣性を含めても短時間で終端速度）で t_s
def ts(mp, w, r1, r2, gam, mass=1e-24):
    ev = lambda t, y: y[0] - r2; ev.terminal = True
    so = solve_ivp(lambda t, y: [y[1], (mp * w ** 2 * y[0] - gam * y[1]) / mass], [0, 1e9], [r1, 0], events=ev, rtol=1e-11, atol=1e-16, method='LSODA')
    return so.t_events[0][0]
vals = [{"m'": 2.0, 'ω': 1.5, 'r': 0.7, 'r_1': 0.5, 'r_2': 0.9, 'γ': 30.0, 'k': 1.0, 'T': 1.3, 'n_1': 2.0},
        {"m'": 1.0, 'ω': 3.0, 'r': 1.2, 'r_1': 1.0, 'r_2': 1.4, 'γ': 50.0, 'k': 2.0, 'T': 3.0, 'n_1': 0.5}]
def nr(s):
    rc, n = evolve(s["m'"], s['ω'], s['r_1'], s['r_2'], s['k'] * s['T'], gam=s['γ'], N=400)
    # セル中心の値から r_1 での値へ外挿：比は解析的な形に頼らず，数値の分布の内挿で読む
    f = np.interp(s['r'], rc, np.log(n)); f1 = np.interp(s['r_1'], rc, np.log(n), left=None)
    f1 = np.log(n[0]) - (np.log(n[1]) - np.log(n[0])) / (rc[1] - rc[0]) * (rc[0] - s['r_1'])
    return s['n_1'] * np.exp(f - f1)
check(__file__, [('1', 'F(r)', lambda s: s["m'"] * s['ω'] ** 2 * s['r']), ('1', 'u(r)', lambda s: s["m'"] * s['ω'] ** 2 * s['r'] / s['γ']),
                 ('2', 't_s', lambda s: ts(s["m'"], s['ω'], s['r_1'], s['r_2'], s['γ'], mass=1e-4)),
                 ('3', 'n(r)', nr), ('4', "m'", float(f'{m4:.2g}')), ('5', 'ε', float(f'{eps:.2g}'))], vals=vals, tol=2e-3)

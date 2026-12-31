# PHY-RIG-031：糸の長さ・棒の長さの拘束を数値的に厳密に解き（展開を使わない），G の変位・回転・高さを差分で求めて周期を出す
import numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def config(al, a, b, l):
    A = np.array([-b + l*np.sin(al), -l*np.cos(al)])
    f = lambda be: np.linalg.norm(np.array([b + l*np.sin(be), -l*np.cos(be)]) - A) - 2*a
    be = -np.arcsin((b - a)/l)
    for _ in range(80):
        h = 1e-7; be -= f(be)/((f(be+h) - f(be-h))/(2*h))
    Bp = np.array([b + l*np.sin(be), -l*np.cos(be)])
    return A, Bp, be
def derivs(a, b, l):
    al0 = np.arcsin((b - a)/l); e = 2e-4
    def st(al):
        A, Bp, be = config(al, a, b, l); G = (A + Bp)/2; psi = np.arctan2(Bp[1]-A[1], Bp[0]-A[0]); return G, psi, be
    (G0, p0, b0), (Gp, pp, bp), (Gm, pm, bm) = st(al0), st(al0+e), st(al0-e)
    return dict(dbe=(bp-bm)/(2*e), xG=(Gp[0]-Gm[0])/(2*e), psi=(pp-pm)/(2*e), yG2=(Gp[1]+Gm[1]-2*G0[1])/(2*e*e),
                be2=(bp+bm-2*b0)/(2*e*e))
def pars(v):
    a, l, c = v['a'], v['l'], v['c']; return a, c + a, l
V = [dict(a=1.0, l=1.6, c=0.6, ε=0.01, m=1.3, g=9.8), dict(a=0.7, l=2.3, c=-0.45, ε=0.02, m=0.4, g=9.8), dict(a=0.5, l=1.5, c=1.1, ε=0.015, m=2.0, g=1.7)]
for v in V: v['H'] = np.sqrt(v['l']**2 - v['c']**2)
D = {v['a']: derivs(*pars(v)) for v in V}
for v in V:
    d = D[v['a']]; assert abs(d['dbe'] - 1) < 1e-6                                     # (1) β も ε だけ増える
    assert abs(d['be2'] - (-(v['c']/v['H'])*(1 + v['c']/v['a']))) < 1e-4                 # (3) で与えた2次の式
def period(v):
    d = D[v['a']]; Ie = v['m']*(d['xG']**2 + v['a']**2/3*d['psi']**2)
    return 2*np.pi*np.sqrt(Ie/(v['m']*v['g']*2*d['yG2']))
# (5) 交差（b=−a）：H=2a の前後で yG2 の符号が変わる
def y2_cross(H, a=1.0):
    l = np.sqrt(H*H + 4*a*a); return derivs(a, -a, l)['yG2']
assert y2_cross(1.9) < 0 < y2_cross(2.1)
from scipy.optimize import brentq
Hc = brentq(y2_cross, 1.5, 2.5)
check(__file__, [
    ('1', 'Gの移動', lambda v: D[v['a']]['xG']*v['ε']), ('1', '回転角', lambda v: -D[v['a']]['psi']*v['ε']),
    ('2', 'I_e', lambda v: v['m']*(D[v['a']]['xG']**2 + v['a']**2/3*D[v['a']]['psi']**2)),
    ('3', '上昇', lambda v: D[v['a']]['yG2']*v['ε']**2),
    ('4', 'T', period),
    ('5', 'Hの境目', lambda v: Hc*v['a']),
], vals=V, tol=1e-5)

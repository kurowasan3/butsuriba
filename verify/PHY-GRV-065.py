# PHY-GRV-065：ケーブルを細かい要素に分けて上端から下端へ張力を数値積分し，m_c を下端の張力0の条件から数値的に求める
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def model(G, M, w, lam, load=None):
    rg_ = (G*M/w**2)**(1/3)                        # (1) は下で張力の最大位置として別に確かめる
    R, r1 = rg_/4, 2*rg_
    net = lambda r: lam*(G*M/r**2 - w**2*r)          # 単位長さあたりの（引力−向心力に必要な力）
    def T_bottom(mc, extra=0.0):
        Ttop = mc*(w**2*r1 - G*M/r1**2)
        return Ttop - quad(net, R, r1, epsabs=0, epsrel=1e-12)[0] - extra
    extra = 0.0 if load is None else load[0]*(G*M/load[1]**2 - w**2*load[1])
    mc = brentq(lambda x: T_bottom(x, extra), 0, 100*lam*r1)
    rs = np.linspace(R, r1, 20001)
    T = np.array([mc*(w**2*r1 - G*M/r1**2) - quad(net, r, r1, epsrel=1e-11)[0] for r in rs[::50]])
    return rg_, R, r1, mc, rs[::50], T

def get(key):
    def f(v):
        G, M, w, lam = v['G'], v['M'], v['ω'], v['λ']
        rg_, R, r1, mc, rs, T = model(G, M, w, lam)
        if key == 'mc': return mc
        if key in ('Tmax', 'rg'):
            from scipy.optimize import minimize_scalar
            Tf = lambda r: mc*(w**2*r1 - G*M/r1**2) - quad(lambda s: lam*(G*M/s**2 - w**2*s), r, r1, epsrel=1e-12)[0]
            res = minimize_scalar(lambda r: -Tf(r), bounds=(R, r1), method='bounded', options={'xatol': 1e-12*r1})
            return -res.fun if key == 'Tmax' else res.x
        if key == 'dm':
            mc2 = model(G, M, w, lam, load=(v['m_1'], rg_/2))[3]; return mc2 - mc
        if key == 'rG':
            mcab = lam*(r1-R); return (lam*quad(lambda s: s, R, r1)[0] + mc*r1)/(mcab + mc)
    return f

V = [dict(G=1.3, M=2.2, ω=0.7, λ=0.45, m_1=0.31), dict(G=0.8, M=5.1, ω=1.6, λ=1.7, m_1=2.3)]
for v in V: v['r_g'] = (v['G']*v['M']/v['ω']**2)**(1/3)
check(__file__, [
    ('1', 'r_g', get('rg')), ('2', 'm_c', get('mc')), ('3', 'T_max', get('Tmax')),
    ('4', 'Δm', get('dm')), ('5', 'r_G', get('rG')),
], vals=V, tol=1e-5)

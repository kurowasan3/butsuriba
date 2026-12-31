# メタンの燃焼：生成物の組成を辞書で数え上げ，エンタルピー（定圧）・内部エネルギー（定積）の収支を
# 温度の関数として二分法で解く
from scipy.optimize import brentq
BE = {'CH': 414e3, 'OO': 498e3, 'CO': 800e3, 'OH': 463e3}
Q = (4*BE['CH'] + 2*BE['OO']) * -1 + (2*BE['CO'] + 4*BE['OH'])
Cp = {'O2': 33, 'N2': 33, 'CO2': 54, 'H2O': 41}
R = 8.3
def products(lam, air=True):
    d = {'CO2': 1, 'H2O': 2, 'O2': 2*lam - 2}
    if air: d['N2'] = 8*lam
    return d
def T_final(lam, const_p=True, air=True):
    pr = products(lam, air)
    C = sum(n*(Cp[k] - (0 if const_p else R)) for k, n in pr.items())
    return brentq(lambda T: C*(T - 300) - Q, 300, 1e5)
T2 = T_final(1)
lam = brentq(lambda l: T_final(l) - 1500, 1.0, 10)
T4 = T_final(1, const_p=False)
n_before = 1 + 2 + 8; n_after = sum(products(1).values())
P4 = 1.0e5*n_after*T4/(n_before*300)
T5 = T_final(1, air=False)
print(Q, T2, lam, T4, P4, T5)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Q', Q), ('2', '温度', T2), ('3', 'λ', lam), ('4', '温度', T4), ('4', '圧力', P4), ('5', '温度', T5)], tol=2e-2)

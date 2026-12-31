# 水素様イオンの系列：(m, Z) を総当たりで探して2本の波長に合う組を求め，ドップラー幅での分離を近似式で数える
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

R, c, v0 = 1.10e7, 3.0e8, 1.0e5
lam = lambda Z, m, n: 1/(R*Z**2*(1/m**2 - 1/n**2))
hits = [(m, Z) for m in range(1, 9) for Z in range(1, 11)
        if abs(lam(Z, m, m+1) - 449e-9) < 1.5e-9 and abs(lam(Z, m, m+3) - 240e-9) < 1.5e-9]
assert hits == [(4, 3)], hits
m0, Z0 = hits[0]
lim = m0**2/(R*Z0**2)
def nmax(v):
    n = m0 + 1
    while (2*m0**2/(n + 1)**3)*lim > 2*v/c*lim:   # 問題の近似での分離条件（n+1 と n+2 も分離できるか）
        n += 1
    return n
n1 = nmax(v0); n2 = nmax(v0/8)
assert n1 == 36 and 71 <= n2 <= 73
mm = sp.symbols('m', positive=True)
ratio = (1/mm**2 - 1/(mm + 3)**2)/(1/mm**2 - 1/(mm + 1)**2)
assert sp.simplify(ratio - 3*(2*mm + 3)*(mm + 1)**2/((2*mm + 1)*(mm + 3)**2)) == 0
check(__file__, [('1', 'λ_1/λ_2', ratio), ('2', 'm', m0), ('2', 'Z', Z0), ('3', 'λ_∞', lim), ('4', 'n', n1), ('5', '倍', round(n2/n1))],
      vals=[{mm: 4}, {mm: 2.5}], tol=1e-2)

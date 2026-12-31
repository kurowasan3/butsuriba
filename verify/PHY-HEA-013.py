# 熱電発電機：R を数値で動かして電力の最大を探し，効率は与えられた熱の式から数値で計算する。
# (5) は K=0，R を非常に大きくして数値で極限を確かめる
import numpy as np
from scipy.optimize import minimize_scalar
def circuit(al, r, K, Th, Tc, R):
    dT = Th - Tc; I = al*dT/(R + r)
    P = R*I*I; Qh = K*dT + al*Th*I - r*I*I/2; Qc = K*dT + al*Tc*I + r*I*I/2
    assert abs(Qh - Qc - P) < 1e-9*max(1, abs(P))
    return I, P, Qh
def best(al, r, K, Th, Tc):
    o = minimize_scalar(lambda lR: -circuit(al, r, K, Th, Tc, np.exp(lR))[1], bounds=(np.log(r) - 8, np.log(r) + 8), method='bounded', options={'xatol': 1e-12})
    return np.exp(o.x), -o.fun
sets = [{'α': 3e-4, 'r': 0.01, 'K': 0.02, 'T_h': 450.0, 'T_c': 290.0, 'R': 0.023}, {'α': 1.1e-4, 'r': 0.004, 'K': 0.005, 'T_h': 800.0, 'T_c': 350.0, 'R': 0.002}]
for s in sets: s['ΔT'] = s['T_h'] - s['T_c']; s['Z'] = s['α']**2/(s['K']*s['r'])
C = lambda s, R=None: circuit(s['α'], s['r'], s['K'], s['T_h'], s['T_c'], s['R'] if R is None else R)
num = dict(al=2.0e-4, r=2.0e-3, K=1.0e-2, Th=500.0, Tc=300.0)
Rb, Pm = best(*num.values()); _, P, Qh = circuit(*num.values(), num['r']); eta = P/Qh
print(Rb, Pm, eta, eta/0.4)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [
  ('1', 'I', lambda s: C(s)[0]), ('1', 'P', lambda s: C(s)[1]),
  ('1', 'R', lambda s: best(s['α'], s['r'], s['K'], s['T_h'], s['T_c'])[0]),
  ('1', 'P_max', lambda s: best(s['α'], s['r'], s['K'], s['T_h'], s['T_c'])[1]),
  ('2', 'Q_h', lambda s: C(s, s['r'])[2]),
  ('3', 'η', lambda s: C(s, s['r'])[1]/C(s, s['r'])[2]),
  ('5', 'η', lambda s: (lambda o: o[1]/o[2])(circuit(s['α'], s['r'], 0.0, s['T_h'], s['T_c'], 1e7*s['r']))),
], vals=sets, tol=2e-6, skip={('4', 'P_max'): '下で照合', ('4', 'η'): '下で照合', ('4', '倍'): '下で照合'})
check(__file__, [('4', 'P_max', Pm), ('4', 'η', eta), ('4', '倍', eta/(200/500))], vals=sets[:1], tol=1.5e-2,
      skip={k: '上で照合' for k in [('1', 'I'), ('1', 'P'), ('1', 'R'), ('1', 'P_max'), ('2', 'Q_h'), ('3', 'η'), ('5', 'η')]})

# PHY-IND-045: コンデンサーの放電で加速される導体棒．回路方程式と運動方程式を数値積分し，効率の最大を数値で探す
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
m, B, l, C, V0, R = sp.symbols('m B l C V_0 R', positive=True)

def run(p, T=None):
    mm, BB, ll, CC, VV, RR = p
    tau_guess = RR*CC
    def rhs(t, y):
        Q, v, H = y
        i = (Q/CC - BB*ll*v)/RR
        return [-i, BB*i*ll/mm, i*i*RR]
    s = solve_ivp(rhs, [0, 60*tau_guess], [CC*VV, 0, 0], rtol=1e-11, atol=1e-14, dense_output=True)
    return s
p = (0.2, 0.8, 0.5, 0.3, 10.0, 0.7)
sub = dict(zip((m, B, l, C, V0, R), p))
s = run(p)
Qf, vf, Hn = s.y[:, -1]
# 記号の答え
vF = C*B*l*V0/(m + C*B**2*l**2); QF = C*B*l*vF; Cp = m/(B**2*l**2); tau = m*R*C/(m + C*B**2*l**2)
H = m*C*V0**2/(2*(m + C*B**2*l**2)); eta = m*C*B**2*l**2/(m + C*B**2*l**2)**2
assert abs(vf/float(vF.subs(sub)) - 1) < 1e-8 and abs(Qf/float(QF.subs(sub)) - 1) < 1e-8 and abs(Hn/float(H.subs(sub)) - 1) < 1e-7
i_ = lambda t: (s.sol(t)[0]/p[3] - p[1]*p[2]*s.sol(t)[1])/p[5]
t1 = 0.1*float(tau.subs(sub)); taun = -t1/np.log(i_(t1)/i_(0))
assert abs(taun/float(tau.subs(sub)) - 1) < 1e-6
assert abs(i_(0) - p[4]/p[5]) < 1e-12
# (3)：流れた電気量と B l v の比が m/(B^2 l^2)
t2 = 0.5*float(tau.subs(sub)); qflow = p[3]*p[4] - s.sol(t2)[0]
assert abs(qflow/(p[1]*p[2]*s.sol(t2)[1])/float(Cp.subs(sub)) - 1) < 1e-8
# (5)：C を変えて効率の最大を数値で探す（R を変えても同じことも確かめる）
def eff(Cv, Rv=0.7):
    q = (p[0], p[1], p[2], Cv, p[4], Rv); ss = run(q)
    return 0.5*p[0]*ss.y[1, -1]**2/(0.5*Cv*p[4]**2)
res = minimize_scalar(lambda c: -eff(c), bounds=(0.05, 5), method='bounded', options={'xatol': 1e-8})
assert abs(res.x/float(Cp.subs(sub)) - 1) < 1e-4 and abs(-res.fun - 0.25) < 1e-8
assert abs(eff(1.0, 0.01) - eff(1.0, 5.0)) < 1e-8

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals = [dict(sub), {m: 1.3, B: .37, l: 1.9, C: 2.3, V0: .71, R: 3.3}]
check(__file__, [('1', 'I_0', V0/R), ('1', 'a_0', B*l*V0/(m*R)), ('2', 'v_f', vF), ('2', 'Q_f', QF), ('3', "C'", Cp), ('3', 'τ', tau),
                 ('4', 'H', H), ('5', 'η', eta), ('5', 'C', Cp), ('5', 'ηの最大値', sp.Rational(1, 4))], vals=vals)
print('OK')

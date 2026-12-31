# 同軸ケーブル：電信方程式を FDTD（蛙跳び）で解き，入口の電圧の時間変化を直接求めて答えと比べる
import numpy as np, sympy as sp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

# (1) 記号で
eps0, mu0, er, a, b, c = sp.symbols('ε_0 μ_0 ε_r a b c', positive=True)
Cp = 2*sp.pi*er*eps0/sp.log(b/a); Lp = mu0/(2*sp.pi)*sp.log(b/a)
v = sp.simplify(1/sp.sqrt(Lp*Cp)); Z0s = sp.simplify(sp.sqrt(Lp/Cp))
assert sp.simplify(v.subs(mu0, 1/(eps0*c**2)) - c/sp.sqrt(er)) == 0
vnum = 3.0e8/np.sqrt(2.25)
# (2) 端の条件から
Vp, Vm, R, Z0 = sp.symbols('V_p V_m R Z_0', positive=True)
G = sp.solve(sp.Eq(Vp + Vm, R*(Vp - Vm)/Z0), Vm)[0]/Vp

def fdtd(term, Z0=1.0, E=1.0, ell=1.0, vv=1.0, N=2000, tend=6.0, val=0.0):
    """term: 'open','short','C','L'。単位系 Z0=v=ell=1"""
    dx = ell/N; dt = 0.5*dx/vv; Lp_ = Z0/vv; Cp_ = 1/(Z0*vv)
    V = np.zeros(N+1); I = np.zeros(N)   # I は半整数点
    IL = 0.0; out_t = []; out_v = []
    t = 0.0
    while t < tend:
        I += -dt/(Lp_*dx)*(V[1:] - V[:-1])
        # 入口：電源 E, 内部抵抗 Z0。節点0 の電荷 C'dx/2
        Iin = (E - V[0])/Z0
        V[0] += dt/(Cp_*dx/2)*(Iin - I[0])
        V[1:-1] += -dt/(Cp_*dx)*(I[1:] - I[:-1])
        if term == 'open':
            V[-1] += dt/(Cp_*dx/2)*(I[-1])
        elif term == 'short':
            V[-1] = 0.0
        elif term == 'C':
            V[-1] += dt/(Cp_*dx/2 + val)*(I[-1])
        elif term == 'L':
            V[-1] += dt/(Cp_*dx/2)*(I[-1] - IL); IL += dt*V[-1]/val
        t += dt; out_t.append(t); out_v.append(V[0])
    return np.array(out_t), np.array(out_v)

T = 1.0
t, Vin = fdtd('open', tend=3.0)
assert abs(np.interp(1.5, t, Vin) - 0.5) < 0.02 and abs(np.interp(2.5, t, Vin) - 1.0) < 0.02
t, Vin = fdtd('short', tend=3.0)
assert abs(np.interp(2.5, t, Vin) - 0.0) < 0.02
tau = 0.3
t, Vin = fdtd('C', val=tau, tend=4.0)   # Z0=1 → C=tau
for tt in [2.1, 2.3, 2.6, 3.2]:
    assert abs(np.interp(tt, t, Vin) - (1 - np.exp(-(tt - 2*T)/tau))) < 0.02, tt
t, Vin = fdtd('L', val=tau, tend=4.0)
for tt in [2.1, 2.3, 2.6, 3.2]:
    assert abs(np.interp(tt, t, Vin) - np.exp(-(tt - 2*T)/tau)) < 0.02, tt
print('FDTD OK')

E, C, Ls, tsym, Ts = sp.symbols('E C L t T', positive=True)
vals = [{er: 2.25, eps0: 1.3, mu0: 0.7, a: 0.4, b: 1.9, c: 3.0, R: 2.3, Z0: 0.8, E: 1.7, C: 0.6, Ls: 1.1, tsym: 3.1, Ts: 1.2},
        {er: 4.1, eps0: 0.5, mu0: 1.6, a: 1.1, b: 2.5, c: 1.4, R: 0.3, Z0: 1.9, E: 0.9, C: 1.4, Ls: 0.5, tsym: 2.9, Ts: 0.7}]
check(__file__, [('1', 'v', c/sp.sqrt(er)), ('1', 'vの値', vnum), ('1', 'Z_0', Z0s),
                 ('2', 'Γ', G), ('2', '開放のΓ', sp.limit(G, R, sp.oo)), ('2', '短絡のΓ', G.subs(R, 0)),
                 ('3', 'x_1', vnum*1.5e-6/2), ('3', 'x_2', vnum*0.80e-6/2),
                 ('4', 'V_C', E*(1 - sp.exp(-(tsym - Ts)/(Z0*C)))),
                 ('5', 'V_in', E*(1 - sp.exp(-(tsym - 2*Ts)/(Z0*C)))), ('5', 'C', 0.30e-6/75),
                 ('6', 'V_in', E*sp.exp(-Z0*(tsym - 2*Ts)/Ls))], vals=vals)

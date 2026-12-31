# 液体くみ上げ装置：液面の高さを状態変数として，体積を少しずつ増やしながら ΔU と仕事を数値で足し合わせ，
# 熱・効率・モル比熱を出す（あふれる段階は液面を L に固定）
import numpy as np, sympy as sp
Pa, rho, g, L, h0, V0, s, V, P, R, dV = sp.symbols('P_a rho g L h_0 V_0 s V P R ΔV', positive=True)
nn = 1.3
D = sp.Symbol('Delta')


def spill(sv):
    Pav, rv, gv, Lv = (float(sv[k]) for k in (Pa, rho, g, L)); dVv = float(sv[dV]) if dV in sv else float(sv[D])*float(sv[V])  # 答えの ΔV は Δ×V と読まれる
    Pl = Pav + rv*gv*Lv
    # 気体の状態 (P, V) から温度 T = PV/(nR)，体積を少しずつ増やして足す
    Rv = float(sv[R]); Vs = np.linspace(1.0, 1.0 + dVv, 1001)
    U = 1.5*Pl*Vs
    W = np.trapezoid(np.full_like(Vs, Pl), Vs)
    Q = U[-1] - U[0] + W
    PE = rv*dVv*gv*Lv
    return Pl, Q, PE/Q


def molar(sv):
    # (3) の状態：体積 V で圧力 P のとき．P(V)=P+ρg(V'-V)/s の直線上で数値微分
    Pv, Vv, rv, gv, sv_, Rv = (float(sv[k]) for k in (P, V, rho, g, s, R))
    k = rv*gv/sv_
    h = 1e-6*Vv
    Pf = lambda x: Pv + k*(x - Vv)
    T = lambda x: Pf(x)*x/(nn*Rv)
    dT = T(Vv + h) - T(Vv - h)
    dU = 1.5*nn*Rv*dT
    W = (Pf(Vv + h) + Pf(Vv - h))/2*2*h
    return (dU + W)/(nn*dT)


def Pline(sv):
    Pav, rv, gv, h0v, V0v, Vv, sv_ = (float(sv[k]) for k in (Pa, rho, g, h0, V0, V, s))
    # 液面の上昇 = 押し出した体積 / s
    return Pav + rv*gv*(h0v + (Vv - V0v)/sv_)


vals = [{Pa: 1.2, rho: 0.8, g: 1.1, L: 1.7, h0: 0.4, V0: 0.9, s: 0.6, V: 1.3, P: 2.1, R: 0.9, D: 0.3},
        {Pa: 0.7, rho: 1.5, g: 0.9, L: 0.8, h0: 0.2, V0: 1.4, s: 1.9, V: 0.5, P: 0.8, R: 1.6, D: 0.7}]
num = {Pa: 1.0e5, rho: 1.0e3, g: 9.8, L: 5.1, dV: 1.0e-3, R: 8.31}
_, Qn, eta_n = spill(num)
big = molar({P: 1.0, V: 1.0, rho: 1.0, g: 1.0, s: 1e9, R: 1.0}); small = molar({P: 1.0, V: 1.0, rho: 1.0, g: 1.0, s: 1e-9, R: 1.0})
print(eta_n, Qn, big, small)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'P_L', lambda sv: spill(sv)[0]), ('1', 'Q', lambda sv: spill(sv)[1]), ('2', 'η', lambda sv: spill(sv)[2]),
                 ('3', 'P', Pline), ('3', 'C', molar)], vals=vals, tol=1e-6,
      skip={('2', 'ηの値'): '下で照合', ('2', '熱'): '下で照合', ('4', 's→∞の極限'): '下で照合', ('4', 's→0の極限'): '下で照合'})
check(__file__, [('2', 'ηの値', eta_n), ('2', '熱', Qn), ('4', 's→∞の極限', big), ('4', 's→0の極限', small)], vals={R: 1.0}, tol=3e-2,
      skip={('1', 'P_L'): '上で照合', ('1', 'Q'): '上で照合', ('2', 'η'): '上で照合', ('3', 'P'): '上で照合', ('3', 'C'): '上で照合'})

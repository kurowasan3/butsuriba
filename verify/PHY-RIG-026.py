# PHY-RIG-026：振り子の運動方程式 m l² θ'' = −m g l θ + τ_esc − τ_f sgn(θ') を数値積分し，仕事・定常振幅・ずれの減り方を直接求める
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def run(m, g, l, t0, th1, tf, A0, nper, dir_dep=True, fine=400):
    I = m*l*l; w = np.sqrt(g/l); P = 2*np.pi/w
    def tau_esc(th, om):
        if abs(th) >= th1: return 0.0
        return t0*np.sign(om) if dir_dep else t0*np.sign(th)
    def rhs(t, y):
        th, om, Win, Wl = y
        te = tau_esc(th, om); tl = -tf*np.sign(om)
        return [om, (-m*g*l*th + te + tl)/I, te*om, -tl*om]
    ev = lambda t, y: y[1]; ev.direction = 1          # 左端（θ=−A，ω が負から正）ごとに記録
    s = solve_ivp(rhs, [0, (nper+0.5)*P], [-A0, 0, 0, 0], events=[ev], rtol=1e-10, atol=1e-13, max_step=P/fine)
    return s.t_events[0][1:], s.y_events[0][1:]          # t=0 の出発点を除く

def W_in(v):          # 振幅 A を保つ（損失 0 で τ0 を小さく）1周期の仕事
    t, Y = run(1.0, 9.8, 1.0, v['τ_0']*1e-6, v['θ_1'], 0.0, v['A'], 1, fine=40000)
    return (Y[0][2])*1e6 if abs(Y[0][0]+v['A']) < 1e-4 else np.nan
def W_loss(v):
    t, Y = run(1.0, 9.8, 1.0, 0.0, 0.1, v['τ_f']*1e-6, v['A'], 1)
    return Y[0][3]*1e6
def steady(v, nper=250):
    m, g, l = v['m'], v['g'], v['l']
    t, Y = run(m, g, l, v['τ_0'], v['θ_1'], v['τ_f'], 1.03*v['τ_0']*v['θ_1']/v['τ_f'], nper)
    return -Y[-1][0], [-y[0] for y in Y]
V = [dict(m=0.5, g=9.8, l=0.25, τ_0=1.2e-3, θ_1=0.05, τ_f=6.0e-4, A=0.12),
     dict(m=1.2, g=9.8, l=0.8, τ_0=2.6e-2, θ_1=0.04, τ_f=7.0e-3, A=0.2)]
RES = {}
for v in V:
    Ast, amps = steady(v)
    Ast_th = v['τ_0']*v['θ_1']/v['τ_f']
    u = np.array(amps) - Ast
    k = 40; ratio = (u[k+10]/u[k])**0.1             # 10 周期の平均の比
    RES[v['m']] = (Ast, ratio)
    print('A* 数値', Ast, ' 比', ratio)
# (4) 数値
E_per = 4*2.0e-4*0.10; h = E_per*8.64e4/(2.0*9.8)
# (5) 角だけで決まる力：1周期の仕事
t5, Y5 = run(1.0, 9.8, 1.0, 1e-6, 0.05, 0.0, 0.12, 1, dir_dep=False)
assert abs(Y5[0][2]) < 1e-3*4e-6*0.05, Y5[0][2]          # 4τ0θ1 に比べて十分小さい（0）
check(__file__, [
    ('1', 'W_in', W_in), ('2', 'W_loss', W_loss), ('2', 'A^*', lambda v: RES[v['m']][0]),
    ('3', 'u_{n+1}/u_n', lambda v: RES[v['m']][1]),
    ('4', '落下距離', float(f'{h:.2g}')), ('5', '仕事', 0.0),
], vals=V, tol=2e-3)

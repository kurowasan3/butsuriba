# B=by の中を落下する正方形コイル：磁束を数値積分、力を各辺の I dl×B の和で求め、運動方程式を数値積分して解き直す
import numpy as np
from scipy.integrate import solve_ivp
_xg, _wg = np.polynomial.legendre.leggauss(8)
def quad(f, lo, hi):                                    # 8 点ガウス求積（被積分関数は多項式）
    xm, xr = (hi+lo)/2, (hi-lo)/2
    return (xr*sum(w*f(xm+xr*x) for x, w in zip(_xg, _wg)),)

def model(s):
    a, b, m, R, g = s['a'], s['b'], s['m'], s['R'], s['g']
    flux = lambda y: quad(lambda yy: b*yy*a, y, y+a)[0]
    def force(y, v):                                     # v：下向きの速さ
        h = 1e-6
        emf = -(flux(y+h)-flux(y-h))/(2*h)*(-v)          # dΦ/dt = Φ'(y)·dy/dt, dy/dt=-v；emf = -dΦ/dt
        I = emf/R                                        # 反時計回り（ẑ 向きの磁束に対し右ねじ）を正
        # 反時計回り：下の辺 +x、右の辺 +y、上の辺 -x、左の辺 -y。B=+ẑ by。F = I dl × B
        Fy = 0.0
        Fy += quad(lambda x: I*(-1)*b*y, 0, a)[0]        # 下の辺：dl=+x̂ → x̂×ẑ = -ŷ
        Fy += quad(lambda x: I*(+1)*b*(y+a), 0, a)[0]    # 上の辺：dl=-x̂ → -x̂×ẑ = +ŷ
        return emf, I, Fy                                 # 縦の辺の力は水平で打ち消す
    return flux, force

def solve(s):
    a, b, m, R, g, h = s['a'], s['b'], s['m'], s['R'], s['g'], s['h']
    flux, force = model(s)
    y0, v = 50.0, s['v']
    e1, I1, F1 = force(y0, v); e2, _, _ = force(y0+7.3, v)
    assert abs(e1-e2) < 1e-7*abs(e1)                     # 高さによらない
    # 終端速度：力のつり合い（F は v に比例）
    vf = m*g/(force(y0, 1.0)[2])
    # 放してからの運動：y と v と通過電気量とジュール熱
    def f(t, Y):
        y, vv, q, J = Y; e, I, F = force(y, vv)
        return [-vv, g - F/m, I, I*I*R]
    tau_guess = vf/g
    ev = lambda t, Y: Y[0] - (y0 - h); ev.terminal = True
    sol = solve_ivp(f, [0, 3*h/vf + 100*tau_guess], [y0, 0, 0, 0], events=ev, rtol=1e-10, atol=1e-12, dense_output=True)
    # τ：v(τ) = vf(1-1/e)
    from scipy.optimize import brentq
    tau = brentq(lambda t: sol.sol(t)[1] - vf*(1-np.exp(-1)), 1e-6*tau_guess, 5*tau_guess)
    Q = abs(sol.y_events[0][0][2]); J = sol.y_events[0][0][3]
    # (5) 導線で作る：m=4aSd, R=ρ 4a/S
    vf5 = []
    for S_ in (0.3, 1.7):
        s5 = dict(s, m=4*a*S_*s['d'], R=s['ρ']*4*a/S_); vf5.append(s5['m']*g/(model(s5)[1](y0, 1.0)[2]))
    assert abs(vf5[0]/vf5[1]-1) < 1e-9
    return dict(Phi=flux(s['y']), emf=abs(e1), I=abs(I1), F=abs(F1), Fsign=np.sign(F1), vf=vf, tau=tau, Q=Q, J=J, vend=sol.y_events[0][0][1], vf5=vf5[0])

sets = [{'a': 0.5, 'b': 2.0, 'm': 0.03, 'R': 0.2, 'g': 9.8, 'h': 0.3, 'v': 0.7, 'y': 1.3, 'd': 8.9, 'ρ': 0.017},
        {'a': 0.8, 'b': 1.1, 'm': 0.05, 'R': 0.05, 'g': 9.8, 'h': 0.015, 'v': 1.9, 'y': 0.4, 'd': 2.7, 'ρ': 0.028}]
c = {}
G = lambda k: (lambda s: c.setdefault(tuple(sorted((kk, vv) for kk, vv in s.items() if kk != 'v_f')), solve(s))[k])
for s in sets:
    assert G('Fsign')(s) > 0                    # 上向き
    assert abs(G('vend')(s)/G('vf')(s) - 1) < 1e-8   # h の間に終端速度に達している組
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'Φ', G('Phi')), ('1', '起電力の大きさ', G('emf')), ('2', 'I', G('I')), ('2', '力の大きさ', G('F')), ('2', 'v_f', G('vf')),
                 ('3', 'τ', G('tau')), ('4', 'Q', G('Q')), ('4', 'ジュール熱', G('J')), ('5', 'v_f', G('vf5'))],
      vals=[dict(s, v_f=G('vf')(s)) for s in sets], tol=2e-6)

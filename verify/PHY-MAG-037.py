# PHY-MAG-037 検算：2つの小球を非常に硬いばねでつないだ模型の運動方程式（ローレンツ力のみ）を数値積分し，保存量・周期・反転時の角速度を求める
import sys, pathlib
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

q, m, B, l = 0.8, 1.3, 1.1, 0.9
def run(u, w0, T, k=3e4):
    rP = np.array([l/2, 0.]); rQ = -rP
    vP = np.array([0, u]) + w0*np.array([-rP[1], rP[0]]); vQ = np.array([0, u]) + w0*np.array([-rQ[1], rQ[0]])
    def f(t, y):
        rP, rQ, vP, vQ = y[0:2], y[2:4], y[4:6], y[6:8]
        d = rP - rQ; L = np.linalg.norm(d); n = d/L; Fs = -k*(L - l)*n - 60.0*np.dot(vP - vQ, n)*n   # 伸び縮みの振動だけを減衰させる内力
        aP = (q*B*np.array([vP[1], -vP[0]]) + Fs)/m
        aQ = (-q*B*np.array([vQ[1], -vQ[0]]) - Fs)/m
        return np.concatenate([vP, vQ, aP, aQ])
    return solve_ivp(f, (0, T), np.concatenate([rP, rQ, vP, vQ]), rtol=1e-10, atol=1e-12, method='DOP853', dense_output=True)
def state(s, t):
    y = s.sol(t); d = y[0:2] - y[2:4]; dv = y[4:6] - y[6:8]
    V = (y[4:6] + y[6:8])/2; th = np.arctan2(d[1], d[0]); w = (d[0]*dv[1] - d[1]*dv[0])/np.dot(d, d)
    return V, d, th, w
u = 0.6
# (1) 回転なし：棒は回らず，ばねの伸びから張力の増加
s = run(u, 0.0, 10.0)
V, d, th, w = state(s, 10.0)
assert abs(th) < 1e-8 and abs(V[1] - u) < 1e-4
tension = 3e4*(np.linalg.norm(d) - l)
# (2)(3) わずかに回したときの保存量・V^2・ω^2 を途中の時刻で
w0 = 0.3
s = run(u, w0, 30.0)
Cx, Cy, V2, W2 = [], [], [], []
for t in np.linspace(0, 30, 31):
    V, d, th, w = state(s, t)
    Cx.append(2*m*V[0] - q*B*d[1]); Cy.append(2*m*V[1] + q*B*d[0])
Cx, Cy = np.array(Cx), np.array(Cy)
assert np.ptp(Cx) < 1e-5 and np.ptp(Cy) < 1e-5
# ω^2 の式：エネルギー m u^2 + m l^2 w0^2/4 から θ での値（式の w0 の項を除いた差が -2K qB(1-cosθ)/(m^2 l)）
V, d, th1, w1 = state(s, 1.234)
W2_num = w1**2 - w0**2; V2_num = V @ V
# (4) 小さな振動の周期
s = run(u, 0.01, 40.0)
t = np.linspace(0, 40, 80001); y = s.sol(t); dd = y[0:2] - y[2:4]; th = np.arctan2(dd[1], dd[0])
zc = t[1:][(th[:-1] < 0) & (th[1:] >= 0)]; Tnum = np.mean(np.diff(zc))
# (5) 不安定な場合
u5 = -1.2
assert 2*m*u5 + q*B*l < 0
s = run(u5, 1e-5, 60.0)
t = np.linspace(0, 60, 120001); y = s.sol(t); dd = y[0:2] - y[2:4]; thu = np.unwrap(np.arctan2(dd[1], dd[0]))
k = np.argmax(np.abs(thu) > np.pi)
from scipy.optimize import brentq
tpi = t[k]
V, d, th, wpi = state(s, tpi)
Kn = 2*m*u5 + q*B*l
assert abs(abs(wpi) - 2*np.sqrt(-Kn*q*B/(m*m*l))) < 5e-3, wpi
assert abs(V[1] - (u5 + q*B*l/m)) < 5e-3
# 安定・不安定の境：u_c をはさむ2つの u で
def flips(uu):
    ss = run(uu, 1e-3, 80.0); yy = ss.sol(np.linspace(0, 80, 8001)); de = yy[0:2] - yy[2:4]
    return np.max(np.abs(np.arctan2(de[1], de[0]))) > 1.0
uc = -q*B*l/(2*m)
assert flips(uc - 0.05) and not flips(uc + 0.05)
qs, ms, Bs, ls, us, ths = sp.symbols('q m B l u theta')
check(__file__, [('1', '張力の増加', tension), ('2', 'C_x', Cx.mean()), ('2', 'C_y', Cy.mean()),
                 ('3', 'V^2', V2_num), ('3', 'ω^2', W2_num), ('4', 'T', Tnum), ('5', 'u_c', uc), ('5', 'V_π', V[1] - u5 + u)],
      vals={qs: q, ms: m, Bs: B, ls: l, us: u, ths: th1}, tol=3e-3,
      skip={('5', 'ω_π'): 'u<u_c でのみ実数になる式なので，u=-1.2 の数値計算と上の assert で照合した'})

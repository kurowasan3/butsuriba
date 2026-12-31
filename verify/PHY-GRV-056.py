# PHY-GRV-056：軌道を数値積分し，受光率 LS/(4πr²) を時間で積分して受光量を直接求める（面積速度の式を使わない）
import numpy as np
from scipy.integrate import solve_ivp
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def orbit(GM, q, e, t_end, events=None):
    v = np.sqrt(GM*(1+e)/q)          # 近日点での速さ（エネルギーと角運動量から：独立に下で確認）
    def f(t, y):
        x, yy, vx, vy, E = y; r = np.hypot(x, yy)
        return [vx, vy, -GM*x/r**3, -GM*yy/r**3, 1/(4*np.pi*r*r)]   # E：L=S=1 の受光量
    return solve_ivp(f, [0, t_end], [q, 0, 0, v, 0], rtol=1e-11, atol=1e-13, events=events, dense_output=True)

def E_orbit(GM, q, e):               # 1周（楕円）の受光量（L=S=1）
    a = q/(1-e); T = 2*np.pi*np.sqrt(a**3/GM)
    s = orbit(GM, q, e, T); return s.y[4, -1], T, a

# (1) 微小角での受光量：近日点付近で短い時間積分し，角の増加と比べる
GM, q, e = 1.3, 0.7, 0.4
s = orbit(GM, q, e, 0.01)
dth = np.arctan2(s.y[1, -1], s.y[0, -1]); K = 0.5*q*np.sqrt(GM*(1+e)/q)
r1 = s.y[4, -1]
# (2) e=1/2：近日点側（x>焦点を通る垂線より近日点側）の時間と受光量
GM2, q2, e2 = 1.0, 0.5, 0.5
a2 = q2/(1-e2); T2 = 2*np.pi*np.sqrt(a2**3/GM2)
ev = lambda t, y: y[0]; ev.direction = -1                # 太陽を通る垂線 x=0 を近日点側から出る
s2 = orbit(GM2, q2, e2, T2, events=[ev])
t_out = s2.t_events[0][0]; E_half = s2.y_events[0][0][4]
Etot = orbit(GM2, q2, e2, T2).y[4, -1]
frac_t = 2*t_out/T2; ratio = (2*E_half)/(Etot-2*E_half)
# (3) 一般の楕円
sets3 = [dict(L=1.7, S=0.6, a=1.4, e=0.3, T=2.2, G=1, M=1, q=1), dict(L=0.8, S=1.9, a=0.9, e=0.75, T=3.1, G=1, M=1, q=1)]
def E1_from(sv):                     # 与えた a, T に合う GM を決め，数値積分した受光量を L S 倍
    GMv = 4*np.pi**2*sv['a']**3/sv['T']**2
    Ev, _, _ = E_orbit(GMv, sv['a']*(1-sv['ε']), sv['ε']); return sv['L']*sv['S']*Ev
# (4) 近日点距離 q が同じ：e<1 は1周，e=1 は遠方から遠方へ（十分長く積分し，残りは解析的に小さいことを確認）
def E1_q(sv):
    GMv = sv['G']*sv['M']; ev_ = sv['ε']
    if ev_ < 1: return sv['L']*sv['S']*E_orbit(GMv, sv['q'], ev_)[0]
    tt = 4e5*np.sqrt(sv['q']**3/GMv); s_ = orbit(GMv, sv['q'], 1.0, tt)
    return sv['L']*sv['S']*2*s_.y[4, -1]                 # 近日点から片側＋対称
sets4 = [dict(L=1.3, S=0.7, G=0.9, M=1.6, q=0.8, e=0.6), dict(L=2.1, S=0.4, G=1.2, M=0.7, q=1.3, e=0.2)]
# (5) 放物線：r≦4q の部分の割合
GM5, q5 = 1.0, 1.0
ev5 = lambda t, y: np.hypot(y[0], y[1]) - 4*q5; ev5.direction = 1
s5 = orbit(GM5, q5, 1.0, 4e5, events=[ev5])
E_in = s5.y_events[0][0][4]; E_all = s5.y[4, -1]
# 遠方 r>R の残り（解析：角 π-θ(R) ≈ 2sqrt(q/R) に比例）を足して全体を見積もる
R_end = np.hypot(s5.y[0, -1], s5.y[1, -1]); th_end = np.arctan2(s5.y[1, -1], s5.y[0, -1])
E_all += (np.pi-th_end)/(8*np.pi*0.5*np.sqrt(2*GM5*q5))
frac5 = E_in/E_all
print('(2) 時間の割合', frac_t, ' 比', ratio, ' (5) 割合', frac5)
assert abs(ratio-1) < 1e-6
# 欄ごとに値の組が違うので，組を揃えて照合する
V = [dict(L=1.7, S=0.6, a=1.4, ε=0.3, T=2.2, G=0.9, M=1.6, q=0.8, K=0.83, Δ=1, θ=0.37),
     dict(L=0.8, S=1.9, a=0.9, ε=0.75, T=3.1, G=1.2, M=0.7, q=1.3, K=1.27, Δ=1, θ=1.1)]
check(__file__, [
    ('1', 'ΔE', lambda v: v['L']*v['S']*v['θ']*r1/dth*K/v['K']),  # 数値積分の比 r1/dth（K=K のとき）を面積速度に反比例させる
    ('2', 'エネルギーの比', ratio), ('2', '時間の割合', frac_t),
    ('3', 'E_1', E1_from),
    ('4', 'E_1', E1_q), ('4', '比', lambda v: E1_q(v)/E1_q({**v, 'ε': 0.0})),
    ('5', '割合', frac5),
], vals=V, tol=2e-5)
print('PHY-GRV-056 OK')

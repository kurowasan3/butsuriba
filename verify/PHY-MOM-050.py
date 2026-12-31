# 新作（2026-12-31）：重いばねの一端を一定の速さで引く（境目の伝わる速さ・力・エネルギー・つり下げ）
# 質点 N 個をばねでつないだ鎖を数値積分して，境目の到達時刻・引く力・エネルギーを確かめる
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
Mv, Lv, kv, uv, gv = 0.20, 0.50, 20.0, 0.50, 9.8
N = 300; mseg = Mv/N; ks = kv*N; a = Lv/N          # 質点 i=0 が B，i=N-1 は A の手前，A は手で動かす点
def run(grav):
    # 平衡の伸び：つり下げなら i 番目の下の質量で決まる（変位 0 をつり合いとする）
    def f(t, y):
        x = y[:N]; v = y[N:]
        xA = uv*t
        ext = np.empty(N)                       # ext[i] = 質点 i と i+1（i=N-1 は A）の間のずれの差
        ext[:-1] = x[1:]-x[:-1]; ext[-1] = xA-x[-1]
        Fup = ks*ext                            # 上側（A 側）のばねがずれによって引く力
        Fdn = np.concatenate([[0.0], ks*ext[:-1]])
        acc = (Fup-Fdn)/mseg
        return np.concatenate([v, acc])
    t1 = np.sqrt(Mv/kv)
    s = solve_ivp(f, [0, 1.3*t1], np.zeros(2*N), rtol=1e-8, atol=1e-11, max_step=2e-4, dense_output=True)
    return s, t1
s, t1 = run(False)
assert abs(t1-0.10) < 1e-12
xB = lambda t: s.sol(t)[0]
assert abs(xB(0.85*t1)) < 0.01*uv*t1 and xB(1.15*t1) > 0.05*uv*t1      # B は t1 ごろに動き出す
# 引く力：最後のばねの張力の時間平均
ts = np.linspace(0.3*t1, 0.8*t1, 400)
Fm = np.mean([ks*(uv*t - s.sol(t)[N-1]) for t in ts])
assert abs(Fm - uv*np.sqrt(kv*Mv)) < 0.02*uv*np.sqrt(kv*Mv)
# 境目の速さ c：半分の点が動き出す時刻
half = N//2; th = ts[np.argmax([s.sol(t)[half] > 0.5*uv*0.0 + 1e-3*uv*t1 for t in ts])]
c_num = (Lv/2)/th
assert abs(c_num - Lv*np.sqrt(kv/Mv)) < 0.06*Lv*np.sqrt(kv/Mv)
# エネルギー：t = 0.9 t1 での運動エネルギーと弾性エネルギーが等しく，和が手の仕事
t = 0.9*t1; y = s.sol(t); x, v = y[:N], y[N:]
KE = 0.5*mseg*np.sum(v**2); ext = np.append(x[1:]-x[:-1], uv*t-x[-1]); PE = 0.5*ks*np.sum(ext**2)
W = uv*np.sqrt(kv*Mv)*uv*t
assert abs(KE/PE-1) < 0.05 and abs((KE+PE)/W-1) < 0.05
# つり下げ：つり合いからのずれは重力によらない（線形）→ 同じ到達時刻．重力を入れて確かめる
def fg(t, y):
    # 絶対座標（下向き正）：A 側 i=N-1 が上．つり合いの位置から始める
    x = y[:N]; v = y[N:]
    xA = -uv*t                                  # A は上（負）へ動く
    pos = np.append(x, xA)                      # pos[i]：B=0 … A=N
    stretch = ks*((pos[:-1]-pos[1:]) - a)       # i と i+1 の間の張力（i が下）
    Fup = -stretch                              # 質点 i を上（負）へ引く
    Fdn = np.concatenate([[0.0], stretch[:-1]])
    return np.concatenate([v, (Fup+Fdn)/mseg + gv])
# つり合い：i と i+1 の間の張力は下側 (i+1) 個の重さ
T = (np.arange(N)+1)*mseg*gv
pos = np.zeros(N+1); 
for i in range(N-1, -1, -1): pos[i] = pos[i+1] + a + T[i]/ks
y0 = np.concatenate([pos[:N], np.zeros(N)])
sg = solve_ivp(fg, [0, 1.3*t1], y0, rtol=1e-8, atol=1e-11, max_step=2e-4, dense_output=True)
dB = lambda t: sg.sol(t)[0] - pos[0]
assert abs(dB(0.85*t1)) < 0.01*uv*t1 and -dB(1.15*t1) > 0.05*uv*t1
assert abs(dB(1.15*t1) + xB(1.15*t1)) < 1e-4                # 水平の場合と同じ動き
assert abs((pos[0]-pos[N]) - (Lv+Mv*gv/(2*kv))) < 1e-3
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
M, L, k, u, c = sp.symbols('M L k u c', positive=True)
cS = L*sp.sqrt(k/M)
vals = [{M: 0.2, L: 0.5, k: 20, u: 0.5, c: 5.0}, {M: 1.3, L: 0.7, k: 3.1, u: 0.2, c: 2.2}]
check(__file__, [('1', 'ε', u/c), ('2', 'F', M*c*u/L), ('2', 'c', cS), ('3', 't_1', sp.sqrt(M/k)), ('3', 'W', M*u**2),
  ('3', '運動エネルギーの割合', KE/(KE+PE)), ('3', '弾性エネルギーの割合', PE/(KE+PE)),
  ('4', 'c', c_num), ('4', 'F', Fm), ('4', 't_1', t1), ('5', '時刻', t1)], vals=vals, tol=0.05)

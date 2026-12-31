# 新作（2026-12-31）：U 字管の浮きと液体の振動
# 液面の位置から全位置エネルギーを直接計算し（数値微分で復元の強さ），運動エネルギーの係数と組み合わせて周期を出す
import numpy as np
def period(rho, S, g, M, a, b, SR):
    # 左（断面積 S）の液面＝浮きの底面の高さ yl，右（断面積 SR）の液面の高さ yr
    # 管の底を高さ 0 とみなし，左の縦の液柱の長さ hl，右 hr（底の横の部分は高さ 0 で位置エネルギー一定）
    d = M/(rho*S)
    def U(x):
        hl0 = 0.3; hr0 = hl0 + d                  # つり合い（右の液面が d 高い）
        hl = hl0 - x; hr = hr0 + x*S/SR
        return rho*g*(S*hl**2/2 + SR*hr**2/2) + M*g*hl
    hstep = 1e-4
    Upp = (U(hstep) - 2*U(0) + U(-hstep))/hstep**2
    assert abs((U(hstep)-U(-hstep))/(2*hstep)) < 1e-6*Upp      # x=0 がつり合い
    meff = M + rho*S*a + rho*SR*b*(S/SR)**2
    return 2*np.pi*np.sqrt(meff/Upp)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
# (1)(3) の数値：M = 0 で ℓ=0.40，d = 0.10
T0v = period(1000, 1e-4, 9.8, 0.0, 0.40, 0.0, 1e-4)
T1v = period(1000, 1e-4, 9.8, 1000*1e-4*0.10, 0.40, 0.0, 1e-4)
cs = [{'ρ': 1000, 'S': 2e-4, 'g': 9.8, 'M': 0.03, 'ℓ': 0.5, 'a': 0.3, 'b': 0.2}, {'ρ': 800, 'S': 5e-4, 'g': 9.8, 'M': 0.1, 'ℓ': 0.9, 'a': 0.6, 'b': 0.25}]
# l は ℓ の読み
for c in cs: c['l'] = c.pop('ℓ')
check(__file__, [('1', 'T_0', lambda V: period(V['ρ'], V['S'], V['g'], 0.0, V['l'], 0.0, V['S'])), ('1', 'T_0の値', T0v),
  ('2', 'd', lambda V: V['M']/(V['ρ']*V['S'])),
  ('3', 'T_1', lambda V: period(V['ρ'], V['S'], V['g'], V['M'], V['l'], 0.0, V['S'])), ('3', 'T_1の値', T1v),
  ('4', 'T_2', lambda V: period(V['ρ'], V['S'], V['g'], V['M'], V['a'], V['b'], 2*V['S']))], vals=cs, tol=5e-3)

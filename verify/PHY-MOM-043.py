# PHY-MOM-043 検算：一定の速さで動く板と壁の間を往復する小球
# 床の座標で P と B の位置を時刻ごとに追う事象シミュレーション（衝突は B の系で相対速度を反転）
import numpy as np, sympy as sp
m, u, U, D, n = sp.symbols('m u U D n', positive=True)

def simulate(mv, uv, Uv, Dv, N=12):
    xB = Dv; xP = Dv; vP = uv          # 壁は x=0．1回目の衝突の瞬間（P は B の位置，右向きに速さ u）
    t = 0.0; rec = []
    for k in range(N):
        rec.append(dict(t=t, u=abs(vP), D=xB))
        v_rel = vP - (-Uv); vP_new = -Uv - v_rel           # B の系で反転
        J = mv*abs(vP_new - vP); Wk = 0.5*mv*(vP_new**2 - vP**2)
        if k == 0: first = dict(speed=abs(vP_new), J=J, W=Wk)
        vP = vP_new
        tw = xP/(-vP); t += tw; xB -= Uv*tw; xP = 0.0; vP = -vP     # 壁へ
        tb = (xB - xP)/(vP + Uv); t += tb; xB -= Uv*tb; xP = xB     # B へ
    return first, rec
f1, rec = simulate(1.0, 1.3, 0.4, 2.0)
inv = [r['D']*(r['u'] + 0.4) for r in rec]
assert max(inv) - min(inv) < 1e-12
_, rec1 = simulate(1.0, 1.0, 1.0, 1.0, 6)
print('u=U:', [(round(r['D'], 6), r['u']) for r in rec1])
k5 = [i for i, r in enumerate(rec1) if abs(r['D'] - 0.2) < 1e-12][0] + 1
ratioK = (rec1[k5-1]['u']/rec1[0]['u'])**2
# U ≪ u：K ∝ D^p の指数を数値で
_, recs = simulate(1.0, 1.0, 1e-4, 1.0, 4000)
Ds = np.array([r['D'] for r in recs]); Ks = np.array([r['u']**2/2 for r in recs])
pfit = np.polyfit(np.log(Ds), np.log(Ks), 1)[0]
print('p fit', pfit, ' k5', k5, ' ratio', ratioK)

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
cache = {}
def S(fn):
    def f(d):
        k = tuple(float(d[s]) for s in (m, u, U, D))
        if k not in cache: cache[k] = simulate(*k)
        return fn(*cache[k])
    return f
nn = 4
_v = [{m: 1.1, u: 1.3, U: 0.4, D: 2.0, n: nn}, {m: 0.3, u: 0.5, U: 1.7, D: 0.8, n: nn}]
check(__file__, [('1', '速さ', S(lambda a, r: a['speed'])), ('1', 'J', S(lambda a, r: a['J'])), ('1', 'W', S(lambda a, r: a['W'])),
                 ('2', 'τ_1', S(lambda a, r: r[1]['t'] - r[0]['t'])), ('2', 'u_2', S(lambda a, r: r[1]['u'])), ('2', 'D_2', S(lambda a, r: r[1]['D'])),
                 ('3', 'u_n', S(lambda a, r: r[nn-1]['u'])), ('3', 'D_n', S(lambda a, r: r[nn-1]['D'])),
                 ('4', '回数', k5), ('4', '何倍か', ratioK)], vals=_v, tol=1e-9,
      skip={('5', 'p'): 'U≪u での指数は数値の当てはめで下の assert で確かめる'})
assert abs(pfit + 2) < 1e-3

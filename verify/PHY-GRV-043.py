# PHY-GRV-043：傾いた円盤銀河．円盤を X 軸のまわりに i 回した3次元のベクトルで視線速度を作り，ドップラーの式で波長を出してから逆算と照合する
import sys, pathlib, math
import numpy as np
def geom(i, V, vs, phi):
    # 視線 = z（遠ざかる向き正）．円盤の面内の基底：X=(1,0,0)，Y=(0,cos i, sin i)
    X = np.array([1, 0, 0]); Y = np.array([0, math.cos(i), math.sin(i)])
    pos = math.cos(phi)*X + math.sin(phi)*Y; vel = V*(-math.sin(phi)*X + math.cos(phi)*Y)
    return pos, vs + vel[2]
def obs(s):
    lp = s['lambda_0']*(1 + geom(s['i'], s['V'], s['v_s'], 0)[1]/s['c'])
    lq = s['lambda_0']*(1 + geom(s['i'], s['V'], s['v_s'], math.pi)[1]/s['c'])
    return lp, lq
# 見かけの軸比：円盤の縁を空の面 (x,y) に投影したときの y の幅 / x の幅
pts = np.array([geom(0.7, 1, 0, p)[0] for p in np.linspace(0, 2*math.pi, 3601)])
assert abs((pts[:, 1].max()-pts[:, 1].min())/(pts[:, 0].max()-pts[:, 0].min()) - math.cos(0.7)) < 1e-6
sets = []
for s in (dict(i=0.7, V=0.002, v_s=0.01, c=1.0, lambda_0=1.3, phi=0.4), dict(i=1.1, V=0.0007, v_s=0.03, c=2.0, lambda_0=0.6, phi=2.2)):
    lp, lq = obs(s); s.update(lambda_P=lp, lambda_Q=lq); sets.append(s)
# (2)(3) 数値
c, l0, lP, lQ = 3.0e5, 600.00, 607.32, 606.68
vs2 = c*((lP+lQ)/(2*l0) - 1); Vsini = c*(lP-lQ)/(2*l0); V2 = Vsini/math.sqrt(1-0.6**2)
r3 = vs2/70*3.1e22*1.0e-4; M3 = (V2*1e3)**2*r3/6.7e-11
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'b/a', lambda s: math.cos(s['i'])), ('1', 'v_s', lambda s: s['v_s']), ('1', 'V sin i', lambda s: s['V']*math.sin(s['i'])),
                 ('2', 'v_s', round(vs2, 6)), ('2', 'V', round(V2, 6)),
                 ('3', 'r', float(f'{r3:.2g}')), ('3', 'M', float(f'{M3:.2g}')),
                 ('4', 'u', lambda s: geom(s['i'], s['V'], s['v_s'], s['phi'])[1]),
                 ('4', 'R での波長', lambda s: s['lambda_0']*(1 + geom(s['i'], s['V'], s['v_s'], math.pi/2)[1]/s['c'])),
                 ('5', '何倍', round(Vsini**2/V2**2, 6))], vals=sets, tol=1e-6)

# PHY-GRV-047：宇宙エレベーターの昇降機．慣性系で r=R+ut，角 ωt の運動から加速度を数値で作り，
# ケーブルの力 = m×加速度 − 万有引力 を求め，その動径・横向き成分の仕事を数値積分して比べる
import sys, pathlib, math
import numpy as np, warnings
warnings.simplefilter("ignore")
from scipy.integrate import quad
def forces(t, s):
    G, M, m, R, w, u = s['G'], s['M'], s['m'], s['R'], s['omega'], s['u']
    r, th = R + u*t, w*t
    er, et = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    pos = r*er; vel = u*er + r*w*et
    # 加速度は位置を数値微分して作る（極座標の公式は使わない）
    h = 1e-4*max(1/w, 1.0)
    P = lambda t_: (R + u*t_)*np.array([math.cos(w*t_), math.sin(w*t_)])
    acc = (P(t+h) - 2*P(t) + P(t-h))/h**2
    Fc = m*acc + G*M*m*pos/r**3
    return Fc @ er, Fc @ et, vel
def rG(s): return (s['G']*s['M']/s['omega']**2)**(1/3)
def works(s):
    tG = (rG(s) - s['R'])/s['u']
    W1 = quad(lambda t: forces(t, s)[0]*(forces(t, s)[2] @ np.array([math.cos(s['omega']*t), math.sin(s['omega']*t)])), 0, tG, limit=200)[0]
    W2 = quad(lambda t: forces(t, s)[1]*(forces(t, s)[2] @ np.array([-math.sin(s['omega']*t), math.cos(s['omega']*t)])), 0, tG, limit=200)[0]
    return W1, W2
sets = [dict(G=1.0, M=2.0, m=0.7, R=1.0, omega=0.5, u=0.05, r=1.3), dict(G=1.3, M=1.1, m=1.6, R=0.8, omega=0.9, u=0.02, r=1.0)]
for s in sets:
    s['r_G'] = rG(s)
    tr = (s['r'] - s['R'])/s['u']; Fr, Ft, _ = forces(tr, s); s['_F'], s['_f'] = Fr, Ft
    s['_W1'], s['_W2'] = works(s)
    E = lambda r: 0.5*s['m']*(s['omega']*r)**2 - s['G']*s['M']*s['m']/r
    assert abs(s['_W1'] + s['_W2'] - (E(s['r_G']) - E(s['R'])))/abs(E(s['R'])) < 1e-6
    assert s['_f'] > 0                                   # 回転の向き
n = 6.6; GM, w, R = 1.0, 1.0, (1.0/1.0)**(1/3)/n         # GM = ω^2 r_G^3, r_G=1
ss = dict(G=1.0, M=1.0, m=1.0, R=1/n, omega=1.0, u=1e-3)
W1, W2 = works(ss); frac = float(f'{W2/(W1+W2):.2g}')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'r_G', lambda s: s['r_G']), ('2', 'F', lambda s: s['_F']), ('2', 'W_1', lambda s: s['_W1']),
                 ('3', 'f', lambda s: s['_f']), ('4', 'W_2', lambda s: s['_W2']), ('5', '割合', frac)], vals=sets, tol=1e-5)

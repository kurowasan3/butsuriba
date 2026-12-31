# 回転する半円形コイル：磁束（格子で面積を数える）と、∮(v×B)·dl（運動起電力）の 2 通りで起電力を求め、電気量・熱・モーメントを数値積分する
import numpy as np

def setup(s):
    B, l, w, R = s['B'], s['l'], s['ω'], s['R']
    T = 2*np.pi/w
    def Bz(x, y): return np.where((x > 0) & (y > 0), -B, 0.0)          # 表→裏 を -z
    # コイルの経路（反時計回りに一周：直径 P→O→Q? 経路は P(上)→弧→Q→直径→P）
    n = 4000
    def path(t):
        a = np.pi/2 + w*t
        th = np.linspace(a, a+np.pi, n)                      # 弧 P→Q
        arc = np.stack([l*np.cos(th), l*np.sin(th)], 1)
        u = np.linspace(0, 1, n)[:, None]
        P, Q = arc[0], arc[-1]
        dia = Q*(1-u) + P*u                                  # 直径 Q→P（O を通る）
        return np.vstack([arc, dia[1:]])
    def emf(t):                                              # ∮ (v×B)·dl、v = ω ẑ × r
        p = path(t); mid = (p[1:]+p[:-1])/2; dl = p[1:]-p[:-1]
        vx, vy = -w*mid[:, 1], w*mid[:, 0]; bz = Bz(mid[:, 0], mid[:, 1])
        fx, fy = vy*bz, -vx*bz                               # v×B（B は z 成分のみ）
        return np.sum(fx*dl[:, 0] + fy*dl[:, 1])
    def flux(t):                                             # 格子で面積を数える
        g = np.linspace(-l, l, 1201); X, Y = np.meshgrid(g, g); a = np.pi/2 + w*t
        ang = np.mod(np.arctan2(Y, X) - a, 2*np.pi)
        inside = (X**2+Y**2 <= l*l) & (ang <= np.pi)
        return np.sum(-Bz(X, Y)*inside)*(g[1]-g[0])**2
    def torque(t):                                           # 電流 I=emf/R が受ける力のモーメント（z 成分）
        I = emf(t)/R; p = path(t); mid = (p[1:]+p[:-1])/2; dl = p[1:]-p[:-1]
        bz = Bz(mid[:, 0], mid[:, 1]); fx, fy = I*dl[:, 1]*bz, -I*dl[:, 0]*bz
        return np.sum(mid[:, 0]*fy - mid[:, 1]*fx)
    return T, emf, flux, torque

def solve(s):
    T, emf, flux, torque = setup(s); R = s['R']
    ts = (np.arange(800)+0.5)*T/800
    e = np.array([emf(t) for t in ts]); dt = T/800
    on = np.abs(e) > 1e-6*np.abs(e).max()
    # 電流が流れる時間帯：T/4〜T/2 と 3T/4〜T
    assert np.all(on == (((ts > T/4) & (ts < T/2)) | (ts > 3*T/4)))
    # 磁束の時間変化と起電力の一致（ファラデーの法則）
    for t in (0.3*T, 0.4*T, 0.85*T):
        h = 1e-3*T; d = -(flux(t+h)-flux(t-h))/(2*h)
        assert abs(abs(d) - abs(emf(t))) < 2e-2*abs(emf(t))
    V = np.abs(e[on]).mean(); assert np.ptp(np.abs(e[on])) < 1e-3*V
    q1 = np.sum(e[(ts > T/4) & (ts < T/2)])*dt/R; qall = np.sum(e)*dt/R
    W = np.sum(e**2/R)*dt
    M = abs(torque(0.4*T))
    return dict(V=V, Q=abs(q1), qall=qall, W=W, M=M)

sets = [{'B': 1.2, 'l': 0.8, 'ω': 2.5, 'R': 0.7}, {'B': 0.5, 'l': 1.6, 'ω': 0.9, 'R': 2.2}]
c = {}
g = lambda k: (lambda s: c.setdefault(tuple(sorted(s.items())), solve(s))[k])
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'V', g('V')), ('2', 'Q', g('Q')), ('2', '電気量の総和', g('qall')), ('3', 'W', g('W')), ('3', '力のモーメントの大きさ', g('M'))],
      vals=sets, tol=2e-3)

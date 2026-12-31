# PHY-SND-025 音の像：到着時刻 t(x_e) を数値で扱い，像の速さ・振動数（位相の数え上げ）・超音速での最初の音を直接求める
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import numpy as np
from scipy.optimize import minimize_scalar
from anscheck import check

def t_arr(xe, h, v, V):
    return xe / v + np.hypot(xe, h) / V

def u_num(xe, h, v, V, d=1e-4):
    return 2 * d / (t_arr(xe + d, h, v, V) - t_arr(xe - d, h, v, V))

def f_num(xe, h, v, V, f0, d=1e-4):
    # 位相 = f0 * 出した時刻．届く時刻で微分した値が聞く振動数
    return f0 * (2 * d / v) / (t_arr(xe + d, h, v, V) - t_arr(xe - d, h, v, V))

sets = []
for (h, v, V, xe, f0) in [(500.0, 68.0, 340.0, -300.0, 440.0), (900.0, 120.0, 330.0, 250.0, 700.0)]:
    th = np.arctan2(h, xe)   # O から像へ向かう向きと x 軸のなす角
    sets.append(dict(h=h, v=v, V=V, x_e=xe, θ=th, f_0=f0, u=u_num(xe, h, v, V)))

# (2) 真上から音が来る瞬間（x_e=0 の音が届く時刻）の飛行機の位置
check(__file__, [
    ('1', 't', lambda s: t_arr(s['x_e'], s['h'], s['v'], s['V'])),
    ('1', 'u', lambda s: u_num(s['h'] / np.tan(s['θ']), s['h'], s['v'], s['V'])),
    ('2', '距離', lambda s: s['v'] * t_arr(0.0, s['h'], s['v'], s['V'])),
    ('2', 'u', lambda s: u_num(0.0, s['h'], s['v'], s['V'])),
    ('2', '比', lambda s: u_num(-1e9, s['h'], s['v'], s['V'], d=1.0) / u_num(1e9, s['h'], s['v'], s['V'], d=1.0)),
    ('3', 'f', lambda s: f_num(s['x_e'], s['h'], s['v'], s['V'], s['f_0'])),
], vals=sets, tol=1e-5, skip={('4', '時間'): '下で照合', ('4', '位置'): '下で照合', ('4', 'tanφ'): '下で照合',
                              ('5', '速さ'): '下で照合', ('5', '振動数'): '下で照合'})

# (4)(5) 超音速：t(x_e) の最小を数値で探す
h, v, V = 1600.0, 400.0, 320.0
r = minimize_scalar(lambda x: t_arr(x, h, v, V), bounds=(-1e5, 1e5), method='bounded', options={'xatol': 1e-8})
t1, x1 = r.fun, r.x
far = abs(u_num(-1e8, h, v, V, d=10.0))
fr = abs(f_num(-1e8, h, v, V, 1.0, d=10.0))
print('最初の音', t1, '飛行機', v * t1, '像', x1, 'tanφ', h / abs(x1), '後方の像', far, fr)
check(__file__, [('4', '時間', t1), ('4', '位置', v * t1), ('4', 'tanφ', h / abs(x1)),
                 ('5', '速さ', far), ('5', '振動数', lambda s: fr * s['f_0'])],
      vals=[{'f_0': 1.0}, {'f_0': 2.3}], tol=1e-4,
      skip={('1', 't'): '上で照合', ('1', 'u'): '上で照合', ('2', '距離'): '上で照合', ('2', 'u'): '上で照合', ('2', '比'): '上で照合', ('3', 'f'): '上で照合'})

# 密閉容器の冷却：露点を「水蒸気がすべて気体と仮定した分圧が飽和水蒸気圧に等しくなる温度」として，
# 各温度で n_v = min(n_w, p_s V/RT) を計算し，全圧・凝縮量を出す
R, V, Mw = 8.31, 8.31e-3, 18.0
ps = {280: 1.0e3, 300: 3.6e3, 320: 1.0e4}
Ptot400 = 1.00e5
# 露点 320 K：その温度での水蒸気分圧 = p_s。400 K までは物質量一定
n_w = ps[320]*V/(R*320)
n_a = Ptot400*V/(R*400) - n_w
def state(T):
    nv = min(n_w, ps[T]*V/(R*T))
    return (n_a + nv)*R*T/V, (n_w - nv)*Mw
# 露点より上で全量気体であることの確認（400 K で全圧 = 比例）
assert abs((n_a + n_w)*R*320/V - Ptot400*320/400) < 1e-6
P300, liq300 = state(300); P280, liq280 = state(280)
assert liq280 > 0 and liq300 > 0
pw400 = n_w*R*400/V
print(n_w*Mw, pw400, n_a, P300, liq300, P280)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', '水の質量', n_w*Mw), ('2', '水蒸気の分圧', pw400), ('2', '空気の物質量', n_a),
                 ('3', '全圧', P300), ('3', '液体の水の質量', liq300), ('4', '全圧', P280)], tol=1.5e-2)

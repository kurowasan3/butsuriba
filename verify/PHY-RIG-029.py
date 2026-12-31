# PHY-RIG-029：さお・柱を剛体として各ちょうつがいの力を未知数にした連立方程式を解き（鉛直成分は不定なので零空間も調べる），水平成分が一意に決まることを確かめて答えと比べる
import numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

def solve(M, g, s_L, s_R, h, b):
    # 未知数（すべて「さおが柱・支柱から受ける力」の x,y）：0-1 左上, 2-3 左下, 4-5 右上, 6-7 右下, 8-9 P, 10-11 Q
    # 位置：P(0,h) Q(0,0)，左上(-b,h) 左下(-b,0) 右上(b,h) 右下(b,0)
    rows, rhs = [], []
    def body(terms, ext):        # terms: (未知数の番号x, 符号, 作用点), ext: (Fx,Fy,点) の外力
        Fx = np.zeros(12); Fy = np.zeros(12); T = np.zeros(12); ex = ey = et = 0.0
        for i, sg, (px, py) in terms:
            Fx[i] += sg; Fy[i+1] += sg; T[i] += -py*sg; T[i+1] += px*sg
        for fx, fy, (px, py) in ext:
            ex += fx; ey += fy; et += px*fy - py*fx
        rows.extend([Fx, Fy, T]); rhs.extend([-ex, -ey, -et])
    # 上のさお：柱から（左上，右上）と支柱 P から受ける力
    body([(0, 1, (-b, h)), (4, 1, (b, h)), (8, 1, (0, h))], [])
    body([(2, 1, (-b, 0)), (6, 1, (b, 0)), (10, 1, (0, 0))], [])
    # 左の柱：さおから受ける力は −(さおが柱から受ける力)，荷物は (−b−s_L, 上の方) に −Mg
    body([(0, -1, (-b, h)), (2, -1, (-b, 0))], [(0, -M*g, (-b-s_L, h+0.3))])
    body([(4, -1, (b, h)), (6, -1, (b, 0))], [(0, -M*g, (b+s_R, h+0.3))])
    A = np.array(rows); r = np.array(rhs)
    x, res, rank, sv = np.linalg.lstsq(A, r, rcond=None)
    assert np.allclose(A @ x, r, atol=1e-10)                 # 解がある（つり合う）
    N = np.linalg.svd(A)[2][rank:]                            # 零空間（不定な部分）
    for k in (0, 2, 4, 6, 8, 10):                             # 水平成分は零空間に含まれない＝一意
        assert np.allclose(N[:, k], 0, atol=1e-10)
    return x

def H(v): return abs(solve(v['M'], v['g'], v['s'], 0, v['h'], 0.37)[0])
def col_top(v): return -solve(v['M'], v['g'], v['s'], 0, v['h'], 0.37)[0]   # 左の柱が上のさおから受ける x 成分（右向き正）
def post_moment(v):
    x = solve(v['M'], v['g'], v['s'], 0, v['h'], 0.37)
    FP, FQ = -x[8], -x[10]                                    # 支柱が受ける水平成分
    assert abs(FP + FQ) < 1e-10 and FP < 0                    # 偶力で P は左向き
    return abs(FP)*v['h']
def both(v, k):
    x = solve(v['M'], v['g'], v['s'], v['s'], v['h'], 0.37)
    return {'tension': abs(x[0]), 'pivot': abs(x[8])}[k]
def feet(v):     # 全体：脚 ±w，荷物 −(b+s), b，台の重さ W0 は中心
    b, W0 = 0.37, 3.1
    xs, ws = [-(b+v['s']), b, 0.0], [v['M']*v['g'], v['M']*v['g'], W0]   # 重力の作用点と大きさ
    A = np.array([[1, 1], [-v['w'], v['w']]])                             # 鉛直のつり合い，原点のまわりのモーメント（反時計回り正）
    r = np.array([sum(ws), sum(wi*xi for wi, xi in zip(ws, xs))])
    NL, NR = np.linalg.solve(A, r)
    return NL - NR
V = [dict(M=2.0, g=9.8, s=0.06, h=0.12, w=0.2), dict(M=0.7, g=9.8, s=0.023, h=0.09, w=0.15)]
for v in V: assert col_top(v) > 0                             # 上のさおは柱を支柱の側（右）へ引く
x1 = solve(2.0, 9.8, 0.06, 0, 0.12, 0.37)
check(__file__, [
    ('1', 'H', H), ('1', 'Hの値', float(f'{H(V[0]):.2g}')),
    ('2', 'モーメント', post_moment),
    ('3', '引く力', lambda v: both(v, 'tension')), ('3', '水平成分', lambda v: both(v, 'pivot')),
    ('4', '差', feet),
], vals=V, tol=1e-8)

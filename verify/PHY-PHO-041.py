# PHY-PHO-041：多光子の光電効果。j 個吸収の率 ∝ Φ^j をパルスについて時間積分してモデル化し，データと照合する
import numpy as np
from scipy.integrate import quad
hc, eV = 1240.0, 1.6e-19
hf = hc/775
# パルスの形（矩形とガウス形の両方）で，パルス1個あたりの j 光子過程の数 ∝ ∫Φ(t)^j dt を数値で
def count(j, Ep, tau, shape):
    if shape == 'rect':
        return quad(lambda t: (Ep/tau)**j, 0, tau)[0]
    s = tau/np.sqrt(2*np.pi)
    return quad(lambda t: (Ep/(np.sqrt(2*np.pi)*s)*np.exp(-t*t/(2*s*s)))**j, -10*s, 10*s)[0]
for shape in ('rect', 'gauss'):
    rX = count(2, 2, 1, shape)/count(2, 1, 1, shape); rY = count(3, 2, 1, shape)/count(3, 1, 1, shape)
    jX, jY = round(np.log2(rX)), round(np.log2(rY))
    assert (jX, jY) == (2, 3)
    tX = count(2, 1, 0.5, shape)/count(2, 1, 1, shape); tY = count(3, 1, 0.5, shape)/count(3, 1, 1, shape)
# 古典的なためこみ：吸収エネルギーは ∫Φ dt（j=1 と同じ）なので τ によらない
assert abs(count(1, 1, 0.5, 'rect')/count(1, 1, 1, 'rect')-1) < 1e-12
# W：X の最大値と j から。Y でも一致すること
W = jX*hf-0.80
assert abs(jY*hf-W-2.40) < 1e-9 and W > hf
# (5)(ii) 候補：W=j hf-0.8 で W>hf を満たし Y=(j+1)hf-W=2.4 となる j が複数ある
cands = [j*hf-0.80 for j in range(1, 6) if j*hf-0.80 > hf and abs((j+1)*hf-(j*hf-0.80)-2.40) < 1e-9]
assert len(cands) >= 2, cands
N = 2.0e-6/(hf*eV)
ratio = 2.0e-6/(1.0e-8*1.0e-13)/1.0e3
print(f'hf={hf:.4f} W={W:.3f} N={N:.3e} 倍={ratio:.3e} τ半分：X {tX:.3f} Y {tY:.3f} 候補 {cands}')

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__, [('1', 'hf', hf), ('2', '群X', jX), ('2', '群Y', jY), ('2', 'W', W), ('3', 'N', N), ('3', '倍', ratio),
                 ('4', '群X', tX), ('4', '群Y', tY)], vals={}, tol=1e-2)

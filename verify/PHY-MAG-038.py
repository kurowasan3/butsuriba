# PHY-MAG-038 検算：磁石の位置を並べ，継ぎ目の左右のすべての組の力を直接足し合わせる（長い鎖は十分多くの個数で）
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check

F1, D = 6.0, 1.0
def split_force(n_left, n_right):
    xl = -D*np.arange(n_left)            # 継ぎ目の左の磁石の中心（右端の磁石が 0）
    xr = D + D*np.arange(n_right)
    r = xr[None, :] - xl[:, None]
    return float(np.sum(F1*(D/r)**4))
f3 = split_force(1, 2)
f12, f23 = split_force(1, 3), split_force(2, 2)
# 両端を引く：各継ぎ目の押し合う力 = 結合力 - F が最初に 0 になる継ぎ目
joints = [split_force(k, 4 - k) for k in (1, 2, 3)]
Fbreak = min(joints); assert joints.index(Fbreak) in (0, 2)
f_end = split_force(1, 200000)
f_mid = split_force(3000, 3000)
print(f3, f12, f23, Fbreak, f_end, f_mid)
r2 = lambda n: sum(1/s for s in range(1, n + 1))     # 1/r^2 なら中央の結合力は限りなく増える
assert r2(10**6) > r2(10**3) + 6
check(__file__, [('1', 'F', round(f3, 1)), ('2', '①②の間', round(f12, 1)), ('2', '②③の間', round(f23, 1)), ('3', 'F', round(Fbreak, 1)),
                 ('4', '端の1個', round(f_end, 1)), ('4', '中央', round(f_mid, 1))], tol=1e-3)

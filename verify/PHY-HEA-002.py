# 熱膨張する棒：重力の仕事・見積もりと、「重力の仕事だけを温度上昇に加減する」モデルが第2法則に反することの確認
import math
g, L, al, c = 9.8, 2.0, 1.2e-5, 450.0
r = g * L * al / c
print('gLα/(2c) =', r / 2)                       # 2.6e-7
print('M/m (1%) =', 0.010 / r - 0.5)             # 1.9e4
assert abs(r / 2 - 2.6e-7) < 0.05e-7 and round((0.010 / r - 0.5) / 1e3) == 19
# 循環：荷重なし(熱容量 C)で T1→T2、おもりをつるして(C - W1) T2→T1。∮dQ/T が正ならクラウジウスの不等式に反する
C, W1, T1, T2 = 1.0, 1e-3, 300.0, 400.0          # W1 = MgLα
s = C * math.log(T2 / T1) + (C - W1) * math.log(T1 / T2)
print('∮dQ/T =', s)
assert s > 0
# 正しい扱い：張力 F 一定の熱容量は，α・長さが一定の近似で (∂C_F/∂F)_T = T(∂²L/∂T²)_F = 0（1次の差は残らない）
import sympy as sp
T, F, a, L0, C0 = sp.symbols('T F alpha L0 C0', positive=True)
length = L0 * (1 + a * T)
print('∂C_F/∂F =', sp.simplify(T * sp.diff(length, T, 2)))
assert T * sp.diff(length, T, 2) == 0

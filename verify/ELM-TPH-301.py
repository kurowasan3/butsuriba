# 時間を細かく刻み、各瞬間の節点の電流の和から電位を解く（三角関数の合成の式は使わない）
import math
N = 3600; V0 = 1.0
def sim(g, neutral):     # g：負荷のコンダクタンス
    amp = [0.0]*3; ne = vn = 0.0; pw = []
    for k in range(N):
        v = [V0*math.sin(2*math.pi*(k/N - j/3)) for j in range(3)]
        n = 0.0 if neutral else sum(a*b for a, b in zip(g, v))/sum(g)
        u = [a - n for a in v]; amp = [max(a, abs(b)) for a, b in zip(amp, u)]
        ne = max(ne, abs(sum(a*b for a, b in zip(g, u)))); vn = max(vn, abs(n)); pw.append(sum(a*b*b for a, b in zip(g, u)))
    return amp, ne, vn, pw
amp, ne, vn, pw = sim([1, 1, 1], True); print('中性線', ne, '電力', min(pw), max(pw)); assert ne < 1e-9 and max(pw) - min(pw) < 1e-9 and abs(pw[0] - 1.5) < 1e-9
line = max(abs(math.sin(2*math.pi*k/N) - math.sin(2*math.pi*(k/N - 1/3))) for k in range(N)); assert abs(line - math.sqrt(3)) < 1e-5
assert abs(sim([0, 1, 1], True)[1] - 1) < 1e-5
a = sim([0, 1, 1], False)[0]; print('負荷1と中性線が切れた', a); assert abs(a[1] - math.sqrt(3)/2) < 1e-5 and abs(a[2] - a[1]) < 1e-5
a, _, vn, _ = sim([2, 1, 1], False); print('負荷1が R/2', a, vn); assert abs(vn - .25) < 1e-6 and abs(a[0] - .75) < 1e-6 and abs(a[1] - math.sqrt(21)/4) < 1e-5
P, V, r = 1.0, 1.0, 0.01                                    # 送電の損失、銅の量が同じ
one = 2*r*(P/V)**2; three = 3*(1.5*r)*(P/3/V)**2; assert abs(three/one - .25) < 1e-12

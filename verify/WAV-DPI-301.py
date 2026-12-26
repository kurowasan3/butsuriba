# 波を1つずつ出して届く時刻から振動数を測る（ドップラーの式を使わない）
def heard(u, w, f0, c=350.0, D=700.0):
    r = []
    for sgn in (1, -1):                         # +1 接近中，-1 離れた後（すれ違いを時刻0とする）
        ts = []
        for k in range(200):
            te = (-1.5 if sgn > 0 else 1.0)+k/f0; xs = u*te      # 音源は右へ u，観測者は左へ w
            ts.append((sgn*(-w*0-xs)+c*te)/(c+sgn*w))             # |−w t − xs| = c(t−te)
        r.append(199/(ts[-1]-ts[0]))
    return r
for a in ((35, 0, 990), (0, 35, 1000)):
    f = heard(*a); print(a, f); assert abs(f[0]-1100) < 1e-6 and abs(f[1]-900) < 1e-6
c = 350.0; u = c*((1100/900)**.5-1)/((1100/900)**.5+1); f0 = (1100*900)**.5
f = heard(u, u, f0); print('u=w', u, f); assert abs(f[0]-1100) < 1e-6 and abs(f[1]-900) < 1e-6
assert abs((1100*9+900*11)/20-990) < 1e-9

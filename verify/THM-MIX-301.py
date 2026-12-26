# 接触を1回ずつ計算する
def mix(m1, T1, m2, T2): return (m1*T1+m2*T2)/(m1+m2)
def serial(n):
    T = 20.0
    for _ in range(n): T = mix(1, T, 1/n, 80)
    return T
def cross(n):
    H = [80.0]*n; C = [20.0]*n
    for j in range(n):
        for i in range(n):
            assert H[i] >= C[j]; H[i] = C[j] = (H[i]+C[j])/2
    return sum(C)/n, sum(H)/n
print([serial(n) for n in (1, 2, 10, 100000)], cross(2), cross(50), cross(400))
assert abs(serial(2)-160/3) < 1e-9 and round(serial(10**6), 1) == 57.9 and cross(2) == (57.5, 42.5) and cross(400)[0] > 75
for n in (3, 7): assert abs(serial(n)-(80-60*(n/(n+1))**n)) < 1e-9

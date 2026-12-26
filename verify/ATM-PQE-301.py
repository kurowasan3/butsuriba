# W と η から3つのデータを作り直して表と比べる（逆向きの確認）＋最小二乗
hc, W, eta, P = 1.24e-6, 2.0, 3.0e-3, 2.0e-3
for lam, V0, I in ((1.24e-6/2.5, .5, 2.4), (1.24e-6/3, 1., 2.0), (3.1e-7, 2., 1.5)):
    E = hc/lam; print(E-W, eta*P/E*1e6); assert abs(E-W-V0) < 1e-9 and abs(eta*P/E*1e6-I) < 1e-9
x = [.5, 1, 2]; y = [1/2.4, 1/2, 1/1.5]; mx = sum(x)/3; my = sum(y)/3
b = sum((a-mx)*(c-my) for a, c in zip(x, y))/sum((a-mx)**2 for a in x); print('W/e =', my/b-mx); assert abs(my/b-mx-2) < 1e-9

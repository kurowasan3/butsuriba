# P19 類題：密閉容器内で沈む鉄球・浮く気泡と液体の運動量，ばねばかりの読み
import sympy as sp
rho,rhos,V,Vb,v,u,W,t,tau,vT,uT,dt,H=sp.symbols('rho rho_s V V_b v u W t tau v_T u_T Delta_t H',positive=True)
# 重心法：球が下に Δ 動く <=> 体積Vの液体が上にΔ
D=sp.symbols('Delta',positive=True)
dMx=rhos*V*D - rho*V*D   # 下向き正の質量×変位
P_total=sp.simplify(dMx/D*v)
P_liq=sp.simplify(P_total-rhos*V*v); print('liquid momentum (down +):',P_liq)
# 気泡（質量0）が上に u：体積Vbの液体が下へ
P_liq_b=sp.simplify(rho*Vb*u); print('liquid momentum with bubble (down +):',P_liq_b)
# 目盛り N = W - dP/dt
vt=vT*(1-sp.exp(-t/tau))
N1=W-sp.diff((rhos-rho)*V*vt,t); print('N ball:',sp.simplify(N1),' at t=0:',N1.subs(t,0))
ut=uT*(1-sp.exp(-t/tau))
N2=W-sp.diff(rho*Vb*ut,t); print('N bubble:',sp.simplify(N2))
# 停止時
print('ball stops: avg N =',W+(rhos-rho)*V*vT/dt,'; bubble stops: avg N =',W+rho*Vb*uT/dt)
# 力積の総和: 0から無限まで (N-W) 積分 = -(rhos-rho)V vT  -> 停止で +(rhos-rho)V vT
print('integral of (N-W) during accel:',sp.integrate(N1-W,(t,0,sp.oo)))
# 数値例
vals={rho:1.4e3,rhos:7.8e3,V:1e-6,vT:0.01,tau:0.002,W:5.0}
print('min reading change (N):',float((N1.subs(t,0)-W).subs(vals)))

# 登録した答え（problem.json の tex の式）との照合
# 液体は容器を満たすので，液体の（質量×重心の高さ）＝一定−ρΣ（物体の体積×高さ）．上向きを正として時間で微分する
_y1,_y2=[sp.Function(q)(t) for q in ('_y1','_y2')]
_liq=sp.diff(-rho*(V*_y1+Vb*_y2),t); _tot=_liq+sp.diff(rhos*V*_y1,t)
_mo=lambda ex,a,b: ex.subs({sp.diff(_y1,t):a,sp.diff(_y2,t):b})                 # 鉄球の速度 a，気泡の速度 b（上向き正）
_zero=lambda q: sp.simplify(q)==0
assert _zero(_mo(_liq,-v,0)-rho*V*v) and _zero(P_liq+rho*V*v)                       # (1) 上向きに ρVv
assert _zero(_mo(_liq,-v,u)-rho*(V*v-Vb*u)) and _zero(-(P_liq+P_liq_b)-rho*(V*v-Vb*u))   # (2)
assert _zero(sp.solve(_mo(_liq,-v,u),v)[0]*V-Vb*u)
_N3=W+sp.diff(_mo(_tot,-vt,0),t); _N4=W+sp.diff(_mo(_tot,0,ut),t)                   # N−W＝全運動量の変化率
_a3=W-(rhos-rho)*V*vT/tau*sp.exp(-t/tau); _a4=W-rho*Vb*uT/tau*sp.exp(-t/tau)
assert _zero(_N3-_a3) and _zero(N1-_a3) and sp.limit(_a3,t,sp.oo)==W                # (3)
assert _zero(_N4-_a4) and _zero(N2-_a4) and (W-_N4).simplify().is_positive          # (4) W より小さい
_N5=W+(0-_mo(_tot,0,uT))/dt; assert _zero(_N5-(W+rho*Vb*uT/dt))                     # (5)
print('PHY-MOM-026：答えの式と一致')

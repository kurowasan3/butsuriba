# 改題（2026-12-30）：2球つき振り子の棒の打撃の中心
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,l,J,d,u,g=sp.symbols('m l J d u g',positive=True)
w0,JO,JA,JB=sp.symbols('omega_0 J_O J_A J_B')
# 角運動量（O まわり）：J d = Σ m r^2 ω
w0s=sp.solve(sp.Eq(J*d,(m*l**2+m*(2*l)**2)*w0),w0)[0]
JOs=sp.solve(sp.Eq(J+JO,m*l*w0s+m*2*l*w0s),JO)[0]
dstar=sp.solve(JOs,d)[0]
# (3) 打撃の中心での弾性衝突：角運動量（O まわり）と運動エネルギー
up,w=sp.symbols('up w')
sols=sp.solve([sp.Eq(m*u*dstar,m*up*dstar+5*m*l**2*w),sp.Eq(m*u**2,m*up**2+5*m*l**2*w**2)],[up,w],dict=True)
sol=[s_ for s_ in sols if s_[w]!=0][0]
# 運動量も保存することを確認
assert sp.simplify(m*u-(m*sol[up]+3*m*l*sol[w]))==0
cosmax=1-sp.Rational(5,2)*m*l**2*sol[w]**2/(3*m*g*l)
# 数値：振れの最大角（非線形の運動方程式）
mv,lv,gv,uv=0.3,0.5,9.8,1.2
f=lambda t,y:[y[1],-(mv*gv*lv+mv*gv*2*lv)*np.sin(y[0])/(5*mv*lv**2)]
ev=lambda t,y:y[1]; ev.terminal=True
s=solve_ivp(f,[0,10],[0,float(sol[w].subs({u:uv,l:lv}))],events=ev,rtol=1e-12,atol=1e-14)
assert abs(np.cos(s.y_events[0][0][0])-float(cosmax.subs({u:uv,l:lv,g:gv})))<1e-9
# (5) 自由な棒：A,B の力積（棒は軽い：和と、たたいた点のまわりのモーメント 0）
sA=sp.solve([sp.Eq(J,JA+JB),sp.Eq(JA*(dstar-l),JB*(2*l-dstar))],[JA,JB])
vA,vB=sA[JA]/m,sA[JB]/m
vO=vA-(vB-vA)            # O は A から ℓ 上：速度は位置の1次関数
# 別の道：重心速度と重心のまわりの回転（I_G = m(ℓ/2)^2*2）
vG=J/(2*m); IG=2*m*(l/2)**2; wG=J*(dstar-sp.Rational(3,2)*l)/IG
assert sp.simplify(vG-wG*sp.Rational(3,2)*l-vO)==0 and sp.simplify(vG+wG*l/2-vB)==0
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{m:0.3,l:0.5,J:0.8,d:0.6,u:1.2,g:9.8},{m:1.1,l:0.9,J:2.3,d:1.7,u:0.7,g:9.8}]
check(__file__,[('1','ω_0',w0s),('2','J_O',JOs),('2','打撃の中心',dstar),('3','Pの速度',sol[up]),('3','角速度',sol[w]),('4','cos(θ_max)',cosmax),('5','Oの点の速さ',sp.Abs(vO)),('5','Bの速さ',vB)],vals=vals)

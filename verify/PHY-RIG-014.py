# 改題（2026-12-30）：段つき車輪（ドラム）の糸を引く台車
import sympy as sp
M,F,r,R,s,phi,v=sp.symbols('M F r R s phi v',positive=True)
# 速度の見方（仕事率）：ドラムの接点の糸の部分の速度を糸方向に射影
u=sp.Matrix([sp.cos(phi),sp.sin(phi)]); p=r*sp.Matrix([sp.sin(phi),-sp.cos(phi)])
om=-v/R                                           # 時計回り
vp=sp.Matrix([v,0])+om*sp.Matrix([-p[1],p[0]])
rate=sp.simplify(vp.dot(u)/v)                     # 手の速さ / 台車の速さ
a_work=F*rate/M
# 力のモーメントの見方：軽い車輪 → 車軸まわりのモーメント和 0
f=sp.symbols('f')
torque_T=(p[0]*F*u[1]-p[1]*F*u[0])               # 張力（接点 p, 向き u）
torque_f=(0*0-(-R)*f)                             # 摩擦力（(0,-R)，水平 f）
fs=sp.solve(sp.Eq(torque_T+torque_f,0),f)[0]
a_force=(F*sp.cos(phi)+fs)/M
assert sp.simplify(a_work-a_force)==0
assert sp.simplify(sp.Abs(fs)-r*F/R)==0
hand=rate.subs(phi,0)*s
phic=sp.solve(sp.Eq(a_force,0),phi)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{M:2.0,F:8.0,r:0.1,R:0.4,s:0.7,phi:0.4},{M:5.0,F:3.0,r:0.3,R:0.5,s:1.3,phi:1.1}]
n4={M:2,F:8,r:1,R:4}
check(__file__,[('1','回転角',s/R),('1','手の移動距離',hand),('2','a',a_work.subs(phi,0)),('3','摩擦力の大きさ',-fs.subs(phi,0)),
  ('4','加速度の大きさ',a_work.subs(phi,0).subs(n4)),('4','摩擦力の大きさ',(-fs).subs(n4)),('5','加速度',a_force),('5','cos(φ_c)',sp.cos(phic[0]))],vals=vals)

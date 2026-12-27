# 台車と砂袋の間の動摩擦力で、相対速度がなくなるまでの運動を追う（運動量保存の式は使わない）
M,m,V,v,f,dt,J=4.0,2.0,3.0,0.0,8.0,1e-6,0.0
while V>v: V-=f/M*dt;v+=f/m*dt;J+=f*dt
print(V,v,J);assert abs(V-2)<1e-4 and abs(J-4)<1e-4
v0=V
for _ in range(1000): V+=0.0/M*dt      # 離れた後は水平方向の力がない
assert V==v0

# 改題（2026-12-30）：おもりを急にのせる・取り除く。振動を粘性で止める数値計算（散逸は気体の内部エネルギーへ）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
R,T0,V0=sp.symbols('R T_0 V_0',positive=True)
def settle(Mload,U0,V0v,Sv=1.0,gv=1.0,c=0.8):
    # y：ピストンの高さ（V=S y）、U：内部エネルギー、p=2U/(3V)
    def f(t,s):
        y,v,U=s; V=Sv*y; p=2*U/(3*V)
        a=(p*Sv-Mload*gv-c*v)/Mload
        dU=-p*Sv*v+c*v*v
        return [v,a,dU]
    s=solve_ivp(f,[0,400],[V0v/Sv,0.0,U0],rtol=1e-10,atol=1e-12)
    y,v,U=s.y[:,-1]; assert abs(v)<1e-6
    return y*Sv,U
# 単位：m g/S = p0 = 1、V0 = 1、R T0 = p0 V0 = 1
p0=1.0; V0v=1.0; U0=1.5*p0*V0v
V1,U1=settle(2.0,U0,V0v); T1=U1/1.5           # T は R T を p0V0 単位で
assert abs(V1-0.7)<1e-5 and abs(T1-1.4)<1e-5
V2=1.0/2; Q1=(U1-1.5)+2*p0*(V1-V2)           # 放熱＝内部エネルギーの減少＋された仕事
V3,U3=settle(1.0,1.5,V2); T3=U3/1.5
assert abs(V3-0.8)<1e-5 and abs(T3-0.8)<1e-5
Q2=(1.5-U3)+p0*(1.0-V3)
net=Q1-Q2; PE=2*1*(1-0.5)*0.5                  # B の位置エネルギーの減少 m g (V0-V0/2)/S
print(V1,T1,Q1,V3,T3,Q2,net)
assert abs(net-0.5)<1e-5
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
vals=[{R:8.31,T0:300.,V0:0.02},{R:1.7,T0:0.6,V0:3.1}]
RT=lambda v:v[R]*v[T0]
check(__file__,[('1','V_1',lambda v:V1*v[V0]),('1','T_1',lambda v:T1*v[T0]),('2','V_2',lambda v:V2*v[V0]),('2','Q_1',lambda v:Q1*RT(v)),
 ('3','V_3',lambda v:V3*v[V0]),('3','T_3',lambda v:T3*v[T0]),('3','Q_2',lambda v:Q2*RT(v)),('4','正味の熱量',lambda v:net*RT(v))],vals=vals,tol=1e-4)

# N23-1: RC with R2 parallel to C; determine R1,R2,C from graphs; half-times ratio
import numpy as np
from scipy.integrate import solve_ivp, quad
V=6.0; R1=2e3; R2=4e3; C=3e-3
f=lambda t,y:[((V-y[0]/C)/R1 - (y[0]/C)/R2)]
s=solve_ivp(f,[0,200],[0.0],max_step=0.01,rtol=1e-11,atol=1e-14,dense_output=True)
IC=lambda t:((V-s.sol(t)[0]/C)/R1-(s.sol(t)[0]/C)/R2)
print('IC(0) mA',IC(0)*1e3,'-> R1=V/IC0 =',V/IC(0))
qf=s.sol(200)[0]; Vf=qf/C; print('Vf',Vf,'qf mC',qf*1e3)
print('area to 20 s (squares of 0.2mC):',quad(IC,0,20,limit=500)[0]/0.2e-3, ' to inf:',quad(IC,0,200,limit=500)[0]/0.2e-3)
# discharge through R2
g=lambda t,y:[-(y[0]/C)/R2]
s2=solve_ivp(g,[0,300],[qf],max_step=0.01,rtol=1e-11,atol=1e-14,dense_output=True)
Id0=qf/C/R2; print('discharge I0 mA',Id0*1e3,' R1+R2=V/Id0=',V/Id0)
from scipy.optimize import brentq
tc=brentq(lambda t:IC(t)-IC(0)/2,0.01,50); td=brentq(lambda t:s2.sol(t)[0]/C/R2-Id0/2,0.01,100)
print('tc',tc,'td',td,'ratio',td/tc)
Vc=s.sol(tc)[0]/C; print('Vc at tc',Vc,'battery current mA',(IC(tc)+Vc/R2)*1e3)

# 登録した答えとの照合（採点欄が無いので、答えの数値を表にして比べる）。問題文と図の値だけから素子の値を決め、微分方程式で確かめる
_r3=lambda x: float(f'{x:.2e}')           # 有効数字3桁に丸める
_ok=lambda a,b: abs(float(a)-float(b))<=1e-9*abs(float(b))
_E,_I0,_Id,_sq=6.00,3.00e-3,1.00e-3,60.0*1*.2e-3        # 起電力、図2の I(0)、S を開いた直後の電流、グラフの面積（電気量）
_R1=_E/_I0                                               # t=0：C の電圧 0、R2 の電流 0
_R2=brentq(lambda r:_E*r/(_R1+r)/r-_Id,1,1e6); _Vf=_E-_R1*_Id    # 十分後は R1、R2 に同じ電流、開いた直後は R2 に V_f がかかる
_C=_sq/_Vf
_i=lambda v:(_E-v)/_R1-v/_R2                             # C に流れ込む電流（節点の電流の和）
_ev=lambda f: (setattr(f,'terminal',True),f)[1]
_c=solve_ivp(lambda t,y:[_i(y[0])/_C,_i(y[0])],[0,400],[0,0],method='LSODA',rtol=1e-11,atol=1e-14)      # 充電：電圧と電気量
assert abs(_c.y[0,-1]-_Vf)<1e-7 and abs(_c.y[1,-1]/_sq-1)<1e-7           # 最後の電圧は V_f、面積は 60 個分
_t1=solve_ivp(lambda t,y:[_i(y[0])/_C],[0,60],[0],rtol=1e-11,atol=1e-13,events=_ev(lambda t,y:_i(y[0])-_i(0)/2)); _v1=_t1.y_events[0][0][0]
_t2=solve_ivp(lambda t,y:[-y[0]/_R2/_C],[0,60],[_Vf],rtol=1e-11,atol=1e-13,events=_ev(lambda t,y:y[0]/_R2-_Id/2))
_ib=(_E-_v1)/_R1; assert abs(_ib-_i(_v1)-_v1/_R2)<1e-12  # 電池の電流＝C へ＋R2 へ
_tex=[('1 R1',_R1,2.00e3),('2 R2',_R2,4.00e3),('2 Vf',_Vf,4.00),('3 C',_C,3.00e-3),('4 電池の電流 mA',_ib*1e3,2.00),
      ('5 t2/t1',_t2.t_events[0][0]/_t1.t_events[0][0],3.00)]
for _m,_x,_f in _tex: assert _ok(_r3(_x),_f) and abs(_x/_f-1)<1e-6, _m   # 名前、計算、答え（ちょうどの値なので丸めによらない）
print('PHY-CAP-007：答えの数値',len(_tex),'個と一致')

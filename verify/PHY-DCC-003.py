# N28-1: determine R, rA, rV from two connections with ideal battery
import sympy as sp
E,R,rA,rV=sp.symbols('E R r_A r_V',positive=True)
# Fig1: voltmeter across R, ammeter in series with (R||V)
I1=E/(rA+R*rV/(R+rV)); V1=E-rA*I1
# Fig2: ammeter in series with R, voltmeter across (R+A) = battery terminals
I2=E/(R+rA); V2=E
val={E:6,R:60,rA:sp.Rational(5,2),rV:228}
print('readings',[sp.nsimplify(z.subs(val)) for z in (I1,V1,I2,V2)])
v1,i1,v2,i2=sp.symbols('V1 I1 V2 I2',positive=True)
rA_e=(v2-v1)/i1; R_e=v2/i2-rA_e; rV_e=v1/(i1-v1/R_e)
for name,ex,tr in [('rA',rA_e,rA),('R',R_e,R),('rV',rV_e,rV)]:
    print(name,sp.simplify(ex.subs({v1:V1,i1:I1,v2:V2,i2:I2})-tr))
num={v1:sp.Rational(57,10),i1:sp.Rational(12,100),v2:6,i2:sp.Rational(96,1000)}
print('numeric rA,R,rV',[sp.nsimplify(z.subs(num)) for z in (rA_e,R_e,rV_e)],'naive',num[v1]/num[i1],num[v2]/num[i2])
# criterion: |err1| = R/(R+rV) vs err2 = rA/R
Rs=sp.symbols('R',positive=True)
print(sp.solve(sp.Eq(Rs/(Rs+rV),rA/Rs),Rs))
print('errors',(R/(R+rV)).subs(val),(rA/R).subs(val), 'Rc',sp.N(((rA+sp.sqrt(rA**2+4*rA*rV))/2).subs(val)))

# 登録した答えとの照合（採点欄が無いので、答えの数値を表にして比べる）。4つの読みとキルヒホッフの式だけから4つの未知数を解く
import numpy as np
from scipy.optimize import brentq
_e,_r,_a,_v=sp.symbols('e r a v',positive=True); _q=sp.Rational
_I1,_V1,_I2,_V2=_q(120,1000),_q('5.70'),_q(96,1000),_q('6.00')
_s=sp.solve([_V1/_r+_V1/_v-_I1, _a*_I1+_V1-_e, _V2-_e, (_r+_a)*_I2-_e],[_e,_r,_a,_v],dict=True); assert len(_s)==1
_E,_R,_A,_Vr=[float(_s[0][k]) for k in (_e,_r,_a,_v)]
def _meas(x,fig):                                           # 抵抗 x をつないだ回路の（電圧計）÷（電流計）
    if fig==1: u=np.linalg.solve([[1/x+1/_Vr,-1],[1,_A]],[0,_E]); return u[0]/u[1]     # 未知数：電圧計の電圧、電流計の電流
    return _E/(_E/(x+_A))
_m1,_m2=_meas(_R,1),_meas(_R,2)
assert abs(_m1-float(_V1/_I1))<1e-9 and abs(_m2-float(_V2/_I2))<1e-9 and _m1<_R<_m2     # 読みを再現し、大小も合う
_d=lambda x: abs(_meas(x,1)-x)/x-abs(_meas(x,2)-x)/x        # 図1と図2の相対誤差の差
_xx=np.geomspace(1e-3,1e6,4001); _sg=np.array([_d(x)<0 for x in _xx])
assert _sg[0] and not _sg[-1] and np.sum(_sg[1:]!=_sg[:-1])==1                          # 図1がよい範囲は 0 からひと続き
_x0=brentq(_d,1,1e3)
_tex=[('1 図1',float(_V1/_I1),47.5,3),('1 図2',float(_V2/_I2),62.5,3),('2 E',_E,6.00,3),('2 rA',_A,2.50,3),
      ('3 R',_R,60.0,3),('3 rV',_Vr,228,3),("4 R' の上限",_x0,25,2)]
for _n,_c,_f,_k in _tex: assert abs(float(f'{_c:.{_k-1}e}')-_f)<=1e-9*_f, _n            # 名前、計算、答え、有効数字の桁
assert abs(_x0-25.2)<.05 and round(100*(_R-_m1)/_R)==21 and round(100*(_m2-_R)/_R)==4   # 解説の数値
print('PHY-DCC-003：答えの数値',len(_tex),'個と一致（境目の計算値 %.2f Ω）'%_x0)

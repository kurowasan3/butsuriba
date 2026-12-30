# J117-1 verification: two LEDs (piecewise-linear) in parallel with common series resistor
import sympy as sp
import numpy as np
from scipy.optimize import brentq
V1t, V2t, r, R = sp.Rational(18,10), sp.Rational(24,10), 10, 20
E, V, Rs = sp.symbols('E V R_s', positive=True)
# (1) LED2 threshold
I1 = (V2t-V1t)/r; E2 = V2t + R*I1
print('(1) E at LED2 on =', E2, float(E2), ' I1 then =', I1)
# (2) E=6.0
sol = sp.solve(sp.Eq((6-V)/R, (V-V1t)/r + (V-V2t)/r), V)[0]
i1 = (sol-V1t)/r; i2 = (sol-V2t)/r
print('(2) VP =', sol, float(sol), ' I1 =', float(i1), ' I2 =', float(i2), ' ratio', float(i2/i1))
# (3) ratio bound with I1max = 0.20 A
VP = V1t + r*sp.Rational(2,10); print('(3) VP at I1=0.2:', VP, ' I2=', (VP-V2t)/r, ' ratio', (VP-V2t)/r/sp.Rational(2,10))
EmaxP = VP + R*(sp.Rational(2,10)+(VP-V2t)/r); print('   E at that point =', EmaxP)
# general: ratio = (V-2.4)/(V-1.8) < 1 always
# (4) series Rs in LED1 branch, equal currents at E=6.0
I = sp.symbols('I', positive=True)
s = sp.solve([sp.Eq(V2t + r*I, V1t + (r+Rs)*I), sp.Eq(6 - (V2t + r*I), R*2*I)], [I, Rs], dict=True)[0]
print('(4) I =', s[I], float(s[I]), ' Rs =', s[Rs], float(s[Rs]))
Rsn = float(s[Rs])
# (5) numeric: for E = 5 and 7, compare currents (piecewise model solved numerically)
def led(Vv, Vt, rr): return max(0.0, (Vv-Vt)/rr)
def currents(En, Rsv):
    # LED1 branch: series Rs+r, threshold 1.8 ; LED2 branch r, threshold 2.4
    f = lambda Vp: (En-Vp)/R - led(Vp,1.8,r+Rsv) - led(Vp,2.4,r)
    Vp = brentq(f, 0, En); return led(Vp,1.8,r+Rsv), led(Vp,2.4,r), Vp
for En in (3.6, 5.0, 6.0, 7.0):
    print('  E=%.1f, Rs=0: I1,I2,VP=' % En, currents(En,0.0), '  Rs=25/3:', currents(En,Rsn))
# E at which LED2 turns on with Rs inserted
E2s = 2.4 + R*(0.6/(r+Rsn)); print('(5) with Rs, LED2 on at E =', E2s)

# 登録した答えとの照合（採点欄が無いので、答えの数値を表にして比べる）。LED の導通・遮断の4通りを仮定し、矛盾の無いものを使う
import itertools
_e=1e-12
def _i12(En,rs):                                           # P の電位を未知数に、P での電流の和 0 を解く
    out=[]
    for on in itertools.product((0,1),(0,1)):
        g=[on[0]/(10.+rs),on[1]/10.]; v=(En/20+g[0]*1.8+g[1]*2.4)/(1/20+sum(g))
        if all((v>=w-_e) if o else (v<=w+_e) for o,w in zip(on,(1.8,2.4))): out.append((g[0]*(v-1.8),g[1]*(v-2.4),v))
    assert out and np.ptp([o[2] for o in out])<1e-9        # 解は1つ
    i=out[0]; assert abs(En*(i[0]+i[1])-20*(i[0]+i[1])**2-i[2]*(i[0]+i[1]))<1e-9     # 電池の供給＝R の消費＋2つの枝へ
    return i
def _on2(rs):                                              # LED2 が光り始める E（LED1 は先に光っている）
    a,b=0.,20.
    for _ in range(60): m=(a+b)/2; a,b=(a,m) if _i12(m,rs)[1]>1e-13 else (m,b)
    assert _i12(a,rs)[0]>0 and _i12(a-.1,rs)[1]==0; return a
_r2=lambda v: float(f'{v:.1e}')                            # 有効数字2桁
_i1,_i2,_=_i12(6.0,0)
_Em=brentq(lambda x:_i12(x,0)[0]-.20,2,50); _q=[(lambda i:i[1]/i[0])(_i12(x,0)) for x in np.linspace(2,_Em,2000)]
assert np.all(np.diff(_q)>=-_e) and _q[-1]<1               # 比は E とともに増え、上限は I1=0.20 A のとき。LED2 も 0.20 A 以下
assert _i12(_Em,0)[1]<.20
_rs=brentq(lambda x:_i12(6.0,x)[0]-_i12(6.0,x)[1],0,100,xtol=1e-12); _ie=_i12(6.0,_rs)
_tex=[('1 E',_on2(0),3.6),('2 I1',_i1,.11),('2 I2',_i2,.048),('3 上限',_q[-1],.70),('4 Rs',_rs,8.3),('4 電流',_ie[0],.072),('5 E',_on2(_rs),3.1)]
for _m,_c,_a in _tex: assert abs(_r2(_c)/_a-1)<1e-9, (_m,_c,_a)      # 名前、計算、答え
for _x in np.linspace(1.85,15,500):                        # (5) 6.0 V より上は LED2、下は LED1 が強い（同じになるのは 6.0 V だけ）
    _p=_i12(_x,_rs); assert (_p[1]>_p[0])==(_x>6.0)
print('PHY-DCC-013：答えの数値',len(_tex),'個と一致。丸める前',[round(float(c),5) for _,c,_ in _tex])

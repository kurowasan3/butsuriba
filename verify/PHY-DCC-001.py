# N25-1 (revised): bridge with capacitors in two arms; A-L: R, L-B: C, A-N: 2C, N-B: 2R, L-N: S + R
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
E,R,C=sp.symbols('E R C',positive=True)
# (1) S open steady: no current; VL=E, VN=0
Q1o,Q2o=C*E,2*C*E
# (2) just after closing S: capacitor voltages continuous
VL0,VN0=E,E-Q2o/(2*C)
print('just after: I_R',(E-VL0)/R,'I_bridge',(VL0-VN0)/R,'I_2R',VN0/(2*R))
iC2N=(VL0-VN0)/R-VN0/(2*R)   # into N plate of C2
Ibat=(E-VL0)/R - iC2N        # battery current out of + terminal = I_R + current into A-plate (= -iC2N)
print('battery current just after',Ibat)
# (3) steady with S closed
I=E/(R+R+2*R); VL=E-R*I; VN=2*R*I; Q1c,Q2c=C*VL,2*C*(E-VN)
print('steady closed: I',I,'Q1',Q1c,'Q2',Q2c)
# (4) open S again
qbat=(Q1o+Q2o)-(Q1c+Q2c); W=E*qbat
U=lambda q1,q2: q1**2/(2*C)+q2**2/(2*2*C)
dU=U(Q1o,Q2o)-U(Q1c,Q2c); print('qbat',qbat,'W',W,'dU',dU,'H',sp.simplify(W-dU))
print('H_R',sp.Rational(1,2)*C*(E-VL)**2,'H_2R',sp.Rational(1,2)*2*C*(E-(E-VN))**2)
# numeric simulation of whole sequence (E=R=C=1)
def make(Sclosed):
    def f(t,y):
        q1,q2,hR,h2R,hb,w=y   # q1: L-plate of C1 ; q2: A-plate of C2
        VL=q1/1.0; VN=1.0-q2/2.0
        iR=(1.0-VL)/1.0; i2R=VN/2.0; ib=(VL-VN)/1.0 if Sclosed else 0.0
        dq1=iR-ib; dq2n=ib-i2R  # N-plate gain
        Ibat=iR-dq2n
        return [dq1,-dq2n,iR**2*1.0,i2R**2*2.0,ib**2*1.0,1.0*Ibat]
    return f
a=solve_ivp(make(True),[0,60],[1,2,0,0,0,0],rtol=1e-11,atol=1e-13,dense_output=True)
y0=a.sol(0); print('num just-after battery current', make(True)(0,y0)[5])
print('num closed final q1,q2',a.y[0,-1],a.y[1,-1])
# find time battery current changes sign
ts=np.linspace(0,10,20001); Ib=[make(True)(0,a.sol(t))[5] for t in ts]
k=next(i for i,v in enumerate(Ib) if v>0); print('battery current sign change near t=',ts[k])
b=solve_ivp(make(False),[0,80],[a.y[0,-1],a.y[1,-1],0,0,0,0],rtol=1e-11,atol=1e-13)
print('num after opening: q1,q2',b.y[0,-1],b.y[1,-1],'H_R',b.y[2,-1],'H_2R',b.y[3,-1],'W',b.y[5,-1],'expected',1/32,1/4,5/4)

# 登録した答えとの照合（枝の電流を未知数にしたキルヒホッフの式。電流は A→L、L→N、N→B、C1 へ、C2 へ、電池の負極→正極が正）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_w=_AL,_LN,_NB,_i1,_i2,_ib,_L,_N,_v1,_v2=sp.symbols('i_AL i_LN i_NB i_1 i_2 i_b V_L V_N v_1 v_2',real=True)
def _net(closed,*cond):                                     # cond：コンデンサーの条件（十分後は電流 0、直後は電圧が前のまま）
    eq=[_ib-_AL-_i2, _AL-_LN-_i1, _LN+_i2-_NB,               # A、L、N での電流の和
        E-_L-R*_AL, _N-2*R*_NB, _L-_v1, E-_N-_v2, (_L-_N-R*_LN) if closed else _LN]
    r=sp.solve(eq+list(cond),_w,dict=True); assert len(r)==1
    return r[0]
_o=_net(False,_i1,_i2); _j=_net(True,_v1-_o[_v1],_v2-_o[_v2]); _c=_net(True,_i1,_i2)
# (4) 開いた後の C dv/dt＝i を文字のまま解き、電気量と熱を時間で積分する
_t=sp.symbols('t',positive=True); _f1,_f2=sp.Function('f1'),sp.Function('f2'); _x,_y=sp.symbols('x y')
_g=_net(False,_v1-_x,_v2-_y)
_s1=sp.dsolve(sp.Eq(C*_f1(_t).diff(_t),_g[_i1].subs(_x,_f1(_t))),_f1(_t),ics={_f1(0):_c[_v1]}).rhs
_s2=sp.dsolve(sp.Eq(2*C*_f2(_t).diff(_t),_g[_i2].subs(_y,_f2(_t))),_f2(_t),ics={_f2(0):_c[_v2]}).rhs
_int=lambda w: sp.simplify(sp.integrate(sp.expand(w.subs({_x:_s1,_y:_s2})),(_t,0,sp.oo)))
_q=_int(_g[_ib]); _HA,_HN=_int(R*_g[_AL]**2),_int(2*R*_g[_NB]**2); _W=E*_q
_En=lambda s: C*s[_v1]**2/2+C*s[_v2]**2
assert sp.simplify(_W-(_En(_o)-_En(_c))-_HA-_HN)==0         # 電池の仕事＝静電エネルギーの増加＋熱
_vals=[{E:1.7,R:.83,C:.37},{E:.61,R:2.3,C:1.9}]
check(__file__, [('1','Lの電位',_o[_L]),('1','Nの電位',_o[_N]),('1','C_1の電気量',C*_o[_v1]),('1','C_2の電気量',2*C*_o[_v2]),
    ('2','L–N間の電流',abs(_j[_LN])),('2','A–L間の電流',_j[_AL]),('2','N–B間の電流',_j[_NB]),('2','電池の電流',abs(_j[_ib])),
    ('3','電池の電流',_c[_ib]),('3','C_1の電気量',C*_c[_v1]),('3','C_2の電気量',2*C*_c[_v2]),
    ('4','通過した電気量',_q),('4','電池の仕事',_W),('4','全体のジュール熱',_HA+_HN),('4','A–L間のジュール熱',_HA),('4','N–B間のジュール熱',_HN)], vals=_vals)
assert _j[_ib].is_negative and _c[_ib].is_positive          # 直後は正極→負極（充電される）、十分後は負極→正極
_u={E:1,R:1,C:1}; _near=lambda a,b: abs(float(a)-float(sp.sympify(b).subs(_u)))<1e-7      # 元の数値積分とも比べる
assert _near(y0[0],_o[_v1]*C) and _near(make(True)(0,y0)[5],_j[_ib]) and _near(a.y[0,-1],C*_c[_v1]) and _near(a.y[1,-1],2*C*_c[_v2])
assert all(_near(b.y[k,-1],v) for k,v in ((0,C*_o[_v1]),(1,2*C*_o[_v2]),(2,_HA),(3,_HN),(5,_W)))
assert np.sum(np.diff(np.sign(Ib))!=0)==1                   # 電池の電流の向きは途中で1回だけ変わる

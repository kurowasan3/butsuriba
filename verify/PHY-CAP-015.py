# T20192-1: two-layer leaky dielectric (Maxwell-Wagner), recovery voltage after short
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
eps,rho,d,S,V0,t=sp.symbols('epsilon rho d S V0 t',positive=True)
C1=eps*S/d; R1=rho*d/S; C2=4*eps*S/d; R2=(rho/2)*d/S
tau1=sp.simplify(R1*C1); tau2=sp.simplify(R2*C2); print('tau1,tau2',tau1,tau2)
C=C1;R=R1
# just after applying V0: capacitive division
V1i=sp.simplify(C2*V0/(C1+C2)); V2i=sp.simplify(C1*V0/(C1+C2)); print('t=0+ V1,V2:',V1i,V2i)
# long after
I=V0/(R1+R2); V1f=sp.simplify(I*R1); V2f=sp.simplify(I*R2); print('steady I,V1,V2:',sp.simplify(I),V1f,V2f)
Qm=sp.simplify(C2*V2f-C1*V1f); print('interface charge Qm=',Qm, ' in units C V0:',sp.simplify(Qm/(C*V0)))
# Qm general formula
# after momentary short: V1'+V2'=0, C2V2'-C1V1'=Qm
V1s=-Qm/(C1+C2); V2s=Qm/(C1+C2); print('after short V1,V2:',sp.simplify(V1s),sp.simplify(V2s))
Vt=sp.simplify(V1s*sp.exp(-t/tau1)+V2s*sp.exp(-t/tau2)); print('V(t)=',Vt)
ts=sp.solve(sp.diff(Vt,t),t); print('t*=',ts); print('Vmax=',sp.simplify(Vt.subs(t,ts[0])))
# heat in R0? none. numeric circuit simulation: nodes; state q1,q2 (charges of C1,C2)
e,r,dd,SS,V=1.0,1.0,1.0,1.0,1.0
c1,c2,r1,r2=e*SS/dd,4*e*SS/dd,r*dd/SS,r/2*dd/SS
Rs=1e-4  # small source resistance
def charge(tt,y,Vs):
    q1,q2=y; v1,v2=q1/c1,q2/c2
    I=(Vs-v1-v2)/Rs   # external current
    return [I-v1/r1, I-v2/r2]
s1=solve_ivp(charge,[0,40],[0,0],args=(V,),method='Radau',rtol=1e-10,atol=1e-12)
q1,q2=s1.y[:,-1]; print('numeric steady V1,V2:',q1/c1,q2/c2,' Qm:',q2-q1)
s2=solve_ivp(charge,[0,1e-2],[q1,q2],args=(0.0,),method='Radau',rtol=1e-10,atol=1e-14)  # short briefly
q1,q2=s2.y[:,-1]; print('after short V1,V2',q1/c1,q2/c2)
def openc(tt,y):
    q1,q2=y; return [-q1/c1/r1,-q2/c2/r2]
s3=solve_ivp(openc,[0,20],[q1,q2],dense_output=True,rtol=1e-11,atol=1e-14)
tt=np.linspace(0,20,200001); yy=s3.sol(tt); Vterm=yy[0]/c1+yy[1]/c2
k=np.argmax(Vterm); print('numeric peak V=',Vterm[k],'at t=',tt[k],' pred',1/30, 2*np.log(2))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_ep,_rp,_l,_A,_q=sp.Symbol("epsilon'",positive=True),sp.Symbol("rho'",positive=True),*sp.symbols('l A q',positive=True)
_E=_q/(_ep*_A); _Rp,_Cp=_E*_l/(_E/_rp*_A),_q/(_E*_l)        # (1) 電荷 ±q の層：電場 → 電圧 El，電流 (E/ρ')A
_V1,_V2,_Cs,_Rs,_ts=sp.symbols('V_1 V_2 C R tau')
_e1,_r1,_e2,_r2=eps,rho,4*eps,rho/2
_free=S/d*(_e2*_V2-_e1*_V1)                                 # 境界面の電荷（分極電荷を除く）＝電束密度の差×S
_two=lambda a,b: (lambda s:(sp.simplify(s[_V1]),sp.simplify(s[_V2])))(sp.solve([a,b],[_V1,_V2],dict=True)[0])
_i=_two(_free,_V1+_V2-V0)                                   # 直後：境界面の電荷は 0
_f=_two(_V1/(_r1*d)-_V2/(_r2*d),_V1+_V2-V0)                 # 十分後：電流密度が等しい
_I=_f[0]/(_r1*d)*S; _Qm=sp.simplify(_free.subs({_V1:_f[0],_V2:_f[1]}))
_s=_two(_free-_Qm,_V1+_V2)                                  # 短絡：境界面の電荷は保存
_y=sp.Function('y')                                         # 開放：各層で（変位電流＋伝導電流）＝0
_V=sum(sp.dsolve(sp.Eq(_e*_y(t).diff(t)/d+_y(t)/(_r*d),0),_y(t),ics={_y(0):_v}).rhs for _e,_r,_v in ((_e1,_r1,_s[0]),(_e2,_r2,_s[1])))
_tm=sp.solve(sp.diff(_V,t),t); assert len(_tm)==1; _tm=_tm[0]
_vals=[{eps:1.3,rho:.7,d:.45,S:2.1,V0:3.7,t:.83,_ep:1.9,_rp:.37,_l:.6,_A:1.4}, {eps:.62,rho:2.3,d:1.2,S:.9,V0:.71,t:2.9,_ep:.4,_rp:3.1,_l:2.2,_A:.3}]
for _v in _vals: _v.update({_Cs:_v[eps]*_v[S]/_v[d],_Rs:_v[rho]*_v[d]/_v[S],_ts:_v[eps]*_v[rho]})
check(__file__, [('1',"R'C'",_Rp*_Cp), ('2','直後のV_1',_i[0]), ('2','直後のV_2',_i[1]), ('2','十分後のV_1',_f[0]), ('2','十分後のV_2',_f[1]),
                 ('3','Q_m',_Qm), ('4','V_1',_s[0]), ('4','V_2',_s[1]), ('5','V(t)',_V), ('5','最大値',_V.subs(t,_tm)), ('5','最大となる時刻',_tm)], vals=_vals)
_lay=lambda e,r: {_ep:e,_rp:r,_l:d,_A:S}
_tex=[('1 R1',_Rp.subs(_lay(_e1,_r1)),_Rs), ('1 C1',_Cp.subs(_lay(_e1,_r1)),_Cs), ('1 R2',_Rp.subs(_lay(_e2,_r2)),_Rs/2), ('1 C2',_Cp.subs(_lay(_e2,_r2)),4*_Cs), ('2 電流',_I,2*V0/(3*_Rs))]
for _n,_c,_g in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(sp.sympify(_g).subs(_v),sp.sympify(_c).subs(_v)), _n
# (3) 条件：厚さも違う2層に電圧をかけ，境界面の電荷の最大を積分で走査。0 になるのは ε1ρ1=ε2ρ2 のときだけ
def _qmax(e1,r1,l1,e2,r2,l2):            # V1+V2=1，全電流が共通：dQm/dt = J1-J2
    _v=lambda Qm: (lambda V1:(V1,1-V1))((e2/l2-Qm)/(e1/l1+e2/l2))
    _T=(e1/l1+e2/l2)/(1/(r1*l1)+1/(r2*l2))
    r=solve_ivp(lambda tt,y:[_v(y[0])[0]/(r1*l1)-_v(y[0])[1]/(r2*l2)],[0,8*_T],[0],rtol=1e-9,atol=1e-12); return np.abs(r.y).max()
for _a in (.25,.5,1,2,4):
    for _b in (.25,.5,1,2,4):
        for _l2 in (.6,1.7): assert (_qmax(1,1,1,_a,_b,_l2)<1e-9)==(_a*_b==1), (_a,_b)
# 数値積分（ε=ρ=d=S=V0=1）との比較と，エネルギーの収支
assert _ok(s1.y[0,-1]/c1,2/3,1e-3) and _ok(s1.y[1,-1]/c2,1/3,1e-3) and _ok(s1.y[1,-1]-s1.y[0,-1],2/3,1e-3)
assert _ok(q1/c1,-2/15,1e-2) and _ok(q2/c2,2/15,1e-2)         # 短絡を 0.01τ 続けた分だけずれる
_o=solve_ivp(lambda tt,y:openc(tt,y[:2])+[(y[0]/c1)**2/r1+(y[1]/c2)**2/r2],[0,60],[-2/15*c1,2/15*c2,0],dense_output=True,rtol=1e-11,atol=1e-14)
_tt=np.linspace(0,20,20001); _w=_o.sol(_tt); _w=_w[0]/c1+_w[1]/c2; _k=np.argmax(_w)
assert _ok(_w[_k],1/30,1e-6) and abs(_tt[_k]-2*np.log(2))<2e-3 and (_w[1:]>0).all()
assert _ok(_o.y[2,-1],(c1+c2)/2*(2/15)**2,1e-6)              # 開放後の発熱＝残っていた静電エネルギー
_h=solve_ivp(lambda tt,y:charge(tt,y[:2],1.)+[(1-y[0]/c1-y[1]/c2)/Rs,(1-y[0]/c1-y[1]/c2)**2/Rs+(y[0]/c1)**2/r1+(y[1]/c2)**2/r2],[0,10],[0]*4,method='Radau',rtol=1e-9,atol=1e-12).y[:,-1]
assert _ok(_h[2],_h[3]+_h[0]**2/2/c1+_h[1]**2/2/c2,1e-6)     # 電池の仕事＝発熱＋静電エネルギー

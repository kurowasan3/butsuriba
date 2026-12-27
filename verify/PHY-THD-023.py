# T20253-1 気体ばねに繰り返し衝突する台車（最大圧縮時に熱浴で冷却）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
K,U0,T0,V0,R,n=sp.symbols('K U_0 T_0 V_0 R n',positive=True)
U0e=sp.Rational(3,2)*R*T0
T1=T0*(1+K/U0e); V1=V0*(T0/T1)**sp.Rational(3,2)
T4=T0*(V1/V0)**sp.Rational(2,3)
Kp=sp.Rational(3,2)*R*(T0-T4)
print("K' =",sp.simplify(Kp), ' == U0K/(U0+K)?', sp.simplify(Kp-U0e*K/(U0e+K)))
print('1/K\'-1/K =',sp.simplify(1/Kp-1/K))
# 熱の収支
Qout=sp.Rational(3,2)*R*(T1-T0); Qin=sp.Rational(3,2)*R*(T0-T4)
print('Qout=K?',sp.simplify(Qout-K),' Qin=K\'?',sp.simplify(Qin-Kp))
# 数値：台車とピストンの運動を直接積分（R=1,T0=1,V0=1,断面積1 => 初期位置x=1）
m=1.0; Rn=1.0; T0n=1.0; V0n=1.0
def push(K,Tstart,Vstart,v0,compress):
    # 気体：p V^{5/3}=const（断熱），体積 V=x（断面積1）
    C=Rn*Tstart/Vstart*Vstart**(5/3)
    def f(t,y): x,v=y; p=C/x**(5/3); return [v,(p)/m]   # 台車は+x向き（体積増）に押される
    if compress:
        ev=lambda t,y: y[1]; ev.terminal=True; ev.direction=1
        s=solve_ivp(f,[0,100],[Vstart,-v0],events=ev,rtol=1e-11,atol=1e-13)
    else:
        ev=lambda t,y: y[0]-V0n; ev.terminal=True; ev.direction=1
        s=solve_ivp(f,[0,100],[Vstart,0.0],events=ev,rtol=1e-11,atol=1e-13)
    return s.y[:,-1]
Kn=1.5*Rn*T0n  # K0=U0
U0n=1.5*Rn*T0n
Ks=[Kn]
for i in range(5):
    v0=np.sqrt(2*Ks[-1]/m)
    x1,_=push(Ks[-1],T0n,V0n,v0,True)          # 最大圧縮体積
    T1n=T0n*(V0n/x1)**(2/3)
    # 保持して T0 に冷却（体積 x1）、解放して膨張
    x2,v2=push(None,T0n,x1,0,False)
    Ks.append(0.5*m*v2**2)
    print(f'collision {i+1}: Vmax-compr={x1:.6f} T1={T1n:.6f} (theory {T0n*(1+Ks[-2]/U0n):.6f})  K={Ks[-1]:.6f}  theory={U0n*Ks[-2]/(U0n+Ks[-2]):.6f}  K0/(n+1)={Kn/(i+2):.6f}')

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_K0=sp.Symbol('K_0',positive=True)
_v=[{_K0:2300.,U0:3700.,T0:297.,V0:.024,n:3},{_K0:5200.,U0:3100.,T0:311.,V0:.017,n:7}]
for _s in _v: _s[R]=_s[U0]/(1.5*_s[T0])                    # U0=(3/2)RT0
_nx=sp.lambdify((K,T0,R),Kp); _hot=sp.lambdify((K,T0,R),T1)
def _Kn(k,s):                      # k 回目に押し返された直後の運動エネルギー（1回ずつ計算する）
    x=s[_K0]
    for _ in range(int(k)): x=_nx(x,s[T0],s[R])
    return x
_ex=sp.lambdify(K,sp.simplify(Kp.subs(R,1/(sp.Rational(3,2)*T0)))); _x,_N=sp.Integer(1),0      # U0=K0=1 として分数のまま計算
while not _x<sp.Rational(1,10): _x=_ex(_x); _N+=1
check(__file__, [('1','T_1',T1.subs(K,_K0)), ('1','V_1',V1.subs(K,_K0)), ('2','K_1',Kp.subs(K,_K0)), ('4','K_n',lambda s:_Kn(s[n],s)),
                 ('5','最高温度',lambda s:_hot(_Kn(s[n]-1,{**s,_K0:s[U0]}),s[T0],s[R])), ('5','最小の n',_N)], vals=_v)
_tex=[('3 放出',Qout.subs(K,_K0),_K0,_v), ('3 吸収',Qin.subs(K,_K0),U0*_K0/(U0+_K0),_v),
      *[(f'4 差 n={_k}',1/_Kn(_k,_s)-1/_Kn(_k-1,_s),1/U0,[_s]) for _s in _v for _k in (1,2,5,9)]]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _i in range(len(Ks)):            # 運動方程式の数値積分（K0=U0）
    assert _ok(Ks[_i],U0n*Kn/(U0n+_i*Kn)), 'K_n 数値積分'
    if _i: _xm,_=push(None,T0n,V0n,np.sqrt(2*Ks[_i-1]/m),True); assert _ok(T0n*(V0n/_xm)**(2/3),(1+1/_i)*T0n), '最高温度 数値積分'
print('PHY-THD-023：記述欄の式',len(_tex),'個と一致')

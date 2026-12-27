# M52-1: orientation-dependent isobaric heating; determine M from timing; switch to isochoric at rim
import sympy as sp
P0,S,L,M,g,H,R,Ta,t1,t2,t=sp.symbols('P0 S L M g H R T_a tau1 tau2 t',positive=True)
x=sp.symbols('x',positive=True)  # x = Mg/S
Pu=P0+x; Pd=P0-x
tau1=sp.Rational(5,2)*Pu*S*L/3/H; tau2=sp.Rational(5,2)*Pd*S*L/3/H
xs=sp.solve(sp.Eq(tau2/tau1,sp.Rational(1,2)),x)[0]; print('Mg/S =',xs)
Pu_,Pd_=Pu.subs(x,xs),Pd.subs(x,xs)
Ta_=Pu_*S*L/3/R; Tb_=Pd_*S*L/3/R; print('Tb/Ta',sp.simplify(Tb_/Ta_))
tau1v=tau1.subs(x,xs)
t_rim=2*tau2.subs(x,xs); print('t_rim/tau1',sp.simplify(t_rim/tau1v))
T_rim=Pd_*S*L/R; print('T_rim/Ta',sp.simplify(T_rim/Ta_))
t_star=t_rim+sp.Rational(3,2)*S*L*(Pu_-Pd_)/H; print('t*/tau1',sp.simplify(t_star/tau1v))
T_star=Pu_*S*L/R; print('T*/Ta',sp.simplify(T_star/Ta_))
Tt=T_rim+H*(t-t_rim)/(sp.Rational(3,2)*R); print('T(t)/Ta =',sp.simplify((Tt/Ta_).subs(t,sp.Symbol('s')*tau1v)))
# energy check over whole exp2 to t*
Qtot=H*t_star; dU=sp.Rational(3,2)*R*(T_star-Tb_); Wg=Pd_*S*(2*L/3)
print('energy residual',sp.simplify(Qtot-dU-Wg))
# numeric independent stepping: march heat input in small dt with state switching
import numpy as np
P0n,Sn,Ln,Rn=1.0e5,1.0e-2,0.6,8.31; xn=P0n/3; Hn=50.0
V=Sn*Ln/3; T=(P0n-xn)*V/Rn; dt=1e-3; tt=0.0; Tb=T
while True:
    dQ=Hn*dt
    if V<Sn*Ln-1e-15:
        P=P0n-xn; dT=dQ/(2.5*Rn); V=min(Rn*(T+dT)/P,Sn*Ln); T=T+dT
    else:
        T+=dQ/(1.5*Rn)
    tt+=dt
    if V>=Sn*Ln and Rn*T/V>=P0n+xn: break
tau1n=2.5*(P0n+xn)*Sn*Ln/3/Hn; Tan=(P0n+xn)*Sn*Ln/3/Rn
print('numeric t*/tau1',tt/tau1n,' T*/Ta',T/Tan,' Tb/Ta',Tb/Tan)

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{P0:1.013e5,S:.0137,L:.61,R:8.31,H:47,'s':1.37}, {P0:9.6e4,S:.0083,L:.94,R:8.31,H:83,'s':2.6}]
_s0=sp.Symbol('s')                                         # t/τ1
_tex=[('1 Mg/S',xs,P0/3), ('1 T_a',Ta_,4*P0*S*L/(9*R)), ('2 加熱前の温度',Tb_/Ta_,sp.Rational(1,2)),
      ('3 縁に達する時刻',t_rim/tau1v,1), ('3 縁に達する温度',T_rim/Ta_,sp.Rational(3,2)),
      ('4 T(t)',(Tt/Ta_).subs(t,_s0*tau1v),5*_s0/3-sp.Rational(1,6)), ('4 時刻',t_star/tau1v,sp.Rational(19,10)), ('4 温度',T_star/Ta_,3)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert sp.simplify(Qtot-dU-Wg)==0
assert _ok(Tb/Tan,_tex[2][2]) and _ok(tt/tau1n,_tex[6][2],1e-4) and _ok(T/Tan,_tex[7][2],1e-4)      # 時間を刻んだ計算
# (5) 開口端の向きが真上から角 φ のとき、ピストンが縁を押す力 N=(P-P0)S-Mg cosφ（熱の出入りも体積変化も無いので P は一定）
for _s in _vals:
    _N=[float(((Pu_-P0-xs*sp.cos(_a))*S).subs(_s)) for _a in np.linspace(np.pi,0,181)]
    assert all(q>0 for q in _N[:-1]) and abs(_N[-1])<1e-9*_N[0]       # 途中はずっと縁に押しつけられ、真上で 0
print('PHY-THD-004：答えの式',len(_tex),'個と一致')

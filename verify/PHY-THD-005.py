# M53-1: rectangle in P-T diagram (two isobars, two isotherms) -> orientation in P-V
import sympy as sp, numpy as np
R,T0,P0=sp.symbols('R T0 P0',positive=True)
ln2=sp.log(2)
st={'A':(T0,P0),'B':(2*T0,P0),'C':(2*T0,2*P0),'D':(T0,2*P0)}
V={k:R*T/P for k,(T,P) in st.items()}; print({k:sp.simplify(v/(R*T0/P0)) for k,v in V.items()})
def Q(a,b,kind):
    Ta,Pa=st[a];Tb,Pb=st[b]
    if kind=='p': return sp.Rational(5,2)*R*(Tb-Ta)
    if kind=='T': return R*Ta*sp.log(V[b]/V[a])
legs=[('A','B','p'),('B','C','T'),('C','D','p'),('D','A','T')]
Qs=[sp.simplify(Q(*l)) for l in legs]; print('Q legs',Qs)
Wnet=sp.simplify(sum(Qs)); print('W net',Wnet)
# signed area in PV (shoelace on numerical curve)
Rn,T0n,P0n=8.31,300.,1e5
def path():
    pts=[]
    T=np.linspace(T0n,2*T0n,2000); pts+= [(Rn*t/P0n,P0n) for t in T]
    P=np.linspace(P0n,2*P0n,2000); pts+= [(Rn*2*T0n/p,p) for p in P]
    T=np.linspace(2*T0n,T0n,2000); pts+= [(Rn*t/(2*P0n),2*P0n) for t in T]
    P=np.linspace(2*P0n,P0n,2000); pts+= [(Rn*T0n/p,p) for p in P]
    return np.array(pts)
p=path(); x,y=p[:,0],p[:,1]
Wn=np.sum((x[1:]-x[:-1])*(y[1:]+y[:-1])/2)  # integral P dV along path
print('numeric W',Wn,' formula',float(Wnet.subs({R:Rn,T0:T0n})))
# reversed cycle
Qr=[-q for q in Qs]; Qin=sum(q for q in Qr if q.subs({R:1,T0:1}).evalf()>0); W=-Wnet
e=sp.simplify(W/Qin); print('Qin',sp.simplify(Qin),' e',e,float(e),' Carnot',0.5)

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{R:8.31,T0:287,P0:1.013e5}, {R:8.31,T0:341,P0:7.7e4}]
_V0=R*T0/P0; _q=sp.Symbol('_q',positive=True)
_w=[st[a][1]*(V[b]-V[a]) if c=='p' else sp.simplify(sp.logcombine(sp.integrate(R*st[a][0]/_q,(_q,V[a],V[b])))) for a,b,c in legs]      # 各過程でした仕事 ∫PdV
_Q=[sp.Rational(3,2)*R*(st[b][0]-st[a][0])+w for (a,b,c),w in zip(legs,_w)]                                # 第一法則
_inp=[-q for q in _Q if (-q/(R*T0)).evalf(subs={R:1,T0:1})>0]; _eff=-sum(_w)/sum(_inp)                       # 逆向き：吸収するのは2過程
assert len(_inp)==2
_tex=[('1 V_A',V['A'],_V0), ('1 V_B',V['B'],2*_V0), ('1 V_C',V['C'],_V0), ('1 V_D',V['D'],_V0/2),
      ('2 AB',_Q[0],sp.Rational(5,2)*R*T0), ('2 BC',_Q[1],-2*R*T0*ln2), ('2 CD',_Q[2],-sp.Rational(5,2)*R*T0), ('2 DA',_Q[3],R*T0*ln2),
      ('3 仕事',sum(_w),-R*T0*ln2), ('4 効率',_eff,2*ln2/(5+4*ln2)), ('4 効率の数値',sp.Float(f'{float(_eff.subs({R:1,T0:1})):.2g}'),0.18)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert all(sp.simplify(a-b)==0 for a,b in zip(_Q,Qs)) and sp.simplify(e-_eff)==0
assert _ok(Wn,_tex[8][2].subs({R:Rn,T0:T0n}),1e-5)          # 経路の数値積分
_ar=np.sum(x[:-1]*y[1:]-x[1:]*y[:-1])/2; assert _ar>0 and Wn<0          # P-V グラフの符号つき面積が正＝反時計回り、仕事は負
print('PHY-THD-005：答えの式',len(_tex),'個と一致')

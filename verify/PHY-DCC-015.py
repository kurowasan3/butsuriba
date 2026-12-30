# Q158-1 有限はしご形回路: 末端からの逆算(フィボナッチ), 誤差の漸化式, 整合終端
import sympy as sp, numpy as np
R,X,I0=sp.symbols('R X I0',positive=True)
def ladder_input(n,Xend):
    # n sections: series R then shunt; last shunt replaced by Xend
    Z=Xend
    for i in range(n):
        Z = R + (R*Z/(R+Z) if i>0 else Z)
    return sp.simplify(Z)
# all-R ladder
for n in range(1,7): print(n, sp.nsimplify(ladder_input(n,R)/R))
# back-calculation 5 sections, last rung current I0
v=I0*R; i=I0
for sec in range(5):
    if sec>0: i=i+v/R   # add rung current at this node
    v=v+i*R            # series resistor
print('5 sections: V=',sp.simplify(v),' I=',sp.simplify(i),' Rin=',sp.simplify(v/i))
# numerical check by solving Kirchhoff with numpy for 5 sections
import itertools
def solve_ladder(n,Rv=1.0,Xv=1.0,Vin=1.0):
    # nodes 1..n ; node0 = input at Vin ; ground 0V
    A=np.zeros((n,n)); b=np.zeros(n)
    for k in range(n):
        g_sh = 1/Xv if k==n-1 else 1/Rv
        A[k,k]+=1/Rv+g_sh; 
        if k==0: b[k]+=Vin/Rv
        else: A[k,k-1]-=1/Rv; A[k-1,k]-=1/Rv; A[k-1,k-1]+=1/Rv
    V=np.linalg.solve(A,b)
    Iin=(Vin-V[0])/Rv; Ilast=V[-1]/Xv
    return Vin/Iin, Vin/Ilast
print('numeric 5 sections: Rin, V/I_last =',solve_ladder(5))
phi=(1+np.sqrt(5))/2
Rn=[float(ladder_input(n,R).subs(R,1)) for n in range(1,9)]
print('rel err:',[ (r-phi)/phi for r in Rn])
# exact error relation
Rn_=sp.symbols('Rn',positive=True); ph=(1+sp.sqrt(5))/2
lhs=(R+R*Rn_/(R+Rn_))-ph*R; rhs=R**2*(Rn_-ph*R)/((R+Rn_)*(R+ph*R))
print('error relation:',sp.simplify(lhs-rhs))
# matched termination
print('X=0:',[sp.nsimplify(ladder_input(n,sp.Integer(0))/R) for n in range(1,6)])
# matched termination: the last shunt replaced by X; independence of n requires X = R/phi
Xs=sp.symbols('Xs',positive=True)
print('solve Z1=Z2:',sp.solve(sp.Eq(ladder_input(1,Xs),ladder_input(2,Xs)),Xs))
for n in range(1,6): print('X=R/phi, n=',n, sp.nsimplify(sp.simplify(ladder_input(n,R*(sp.sqrt(5)-1)/2)/R)))
print('numeric check X=R/phi n=3:',solve_ladder(3,1.0,(np.sqrt(5)-1)/2)[0])

# 登録した答えとの照合（節点の電流の和の連立方程式を、段数ごとに解き直す。R=1 を単位にする）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def _net(n,x):                                              # x の位置の電流を 1 としたときの V、I（文字か有理数で厳密に）
    v=sp.symbols(f'v0:{n+1}'); i=lambda k:v[k-1]-v[k]       # k 番目の直列抵抗の電流（右向き正）
    eq=[i(k)-v[k]-i(k+1) for k in range(1,n)]+[i(n)-1, v[n]-x]
    s=sp.solve(eq,v,dict=True)[0]; return s[v[0]], sp.factor(s[v[0]]-s[v[1]]), [s[w] for w in v]
_V5,_I5,_v=_net(5,sp.Integer(1))
_pw=sum((_v[k-1]-_v[k])**2+_v[k]**2 for k in range(1,6)); assert _V5*_I5==_pw      # 電池の供給＝各抵抗の消費の和
def _num(n,x):                                              # 同じ方程式の数値版（V=1 をかけて入力電流から合成抵抗）
    A=np.zeros((n,n)); b=np.zeros(n); b[0]=1
    for k in range(n):
        A[k,k]=2+(1/x if x else 1e15) if k==n-1 else 3
        if k==n-1: A[k,k]-=1
        if k: A[k,k-1]=A[k-1,k]=-1
    return 1/(1-np.linalg.solve(A,b)[0])
_Rs=np.array([_num(n,1.) for n in range(1,31)]); _Ri=_num(80,1.)                   # 十分長い回路を R∞ とみなす
assert abs(_num(80,37.)-_Ri)<1e-12                          # 末端の値によらない極限
_d=_Rs[:12]-_Ri; assert np.all(_d>0) and np.all(np.diff(_d)<0)                     # R∞ より大きく、減少する
_nm=[n for n in range(1,31) if (_Rs[n-1]-_Ri)/_Ri<=1.0e-4]; assert _nm==list(range(_nm[0],31))
_u,_rn=sp.symbols('u R_n',positive=True)                    # 先頭の1段＋R_n：節点の電位 u（入力 1）
_us=sp.solve(sp.Eq((1-_u)/R,_u/R+_u/_rn),_u)[0]; _next=sp.simplify(R/(1-_us))
_ri=sp.symbols('R_i',positive=True); _rel=lambda r:_next.subs(_rn,r)               # 差の関係式（R∞ は _next の不動点）
_rt=sp.solve(sp.Eq(_rel(_ri),_ri),_ri); assert len(_rt)==1
assert sp.simplify(_rel(_rn)-_rt[0]-R**2*(_rn-_rt[0])/((R+_rn)*(R+_rt[0])))==0
_x=sp.symbols('x',positive=True); _Z=lambda n,x:sp.cancel(_net(n,x)[0]/_net(n,x)[1])
_xs=sp.solve(sp.Eq(_Z(1,_x),_Z(2,_x)),_x); assert len(_xs)==1                      # (4) 正の解は1つ
_g=np.geomspace(1e-4,1e4,4001); _f=np.array([_num(2,t)-_num(1,t) for t in _g])     # 走査でも符号の変わる所は1つ
_c=np.nonzero(np.diff(np.sign(_f)))[0]; assert len(_c)==1 and _g[_c[0]]<=float(_xs[0])<=_g[_c[0]+1]
_X=float(_xs[0]); assert max(abs(_num(n,_X)-_num(1,_X)) for n in range(1,16))<1e-12
_R0=np.array([_num(n,0) for n in range(1,12)]); assert np.all(_R0<_Ri) and np.all(np.diff(_R0)>0)      # X=0：小さく、増加
_sets=[{R:1.7,I0:.83,_rn:2.9},{R:.61,I0:2.3,_rn:.47}]
check(__file__,[('1','V',_V5*R*I0),('1','I',_I5*I0),('1','R_5',_V5/_I5*R),('3','R_{n+1}',_next),('3','最小のn',_nm[0])],vals=_sets)
_s5=5**.5; _tex=[('2 R∞',_Ri,(1+_s5)/2,1e-9),('2 R∞（式）',float(_rt[0]/R),(1+_s5)/2,1e-9),('4 X',_X,(_s5-1)/2,1e-9),
      ('4 X（R/φ）',_X,1/((1+_s5)/2),1e-9),('4 合成抵抗',_num(7,_X),(1+_s5)/2,1e-9)]
for _m,_c,_a,_t in _tex: assert abs(_c/_a-1)<_t, _m          # 名前、計算、答え、ずれの範囲（R を単位とする）
print('PHY-DCC-015：記述の式',len(_tex),'個と一致')

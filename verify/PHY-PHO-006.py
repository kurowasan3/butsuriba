# P82-1: 2波長で照らした光電管を電源とみなす．折れ線特性と負荷抵抗
import numpy as np, sympy as sp
from scipy.optimize import brentq, minimize_scalar
hc=1240.0; W=2.0
U1=hc/248-W; U2=hc/496-W; print('U1,U2',U1,U2)
I1,I2=0.40,1.20  # μA
# (1) 一様分布モデルの導出: 法線成分 Kn ~ U(0,Kmax), 到達: Kn>=e u → i=I(1-u/U)
u,U,I=sp.symbols('u U I',positive=True)
print(sp.integrate(I/U,(sp.Symbol('k'),u,U)))
def i(u): return I1*max(0,1-u/U1)+I2*max(0,1-u/U2)
Rstar=U2/i(U2); print('R*',Rstar)
for R in [1.0,3.0]:
    us=brentq(lambda x: x/R-i(x),0,U1); print('R',R,'u',us,'i',us/R)
# 解析式
print('R=1:',1.0*(I1+I2)/(1+1.0*(I1/U1+I2/U2)),' R=3:',3*I1/(1+3*I1/U1))
# 最大電力 (数値で全範囲)
uu=np.linspace(0,U1,300001); P=np.array([x*i(x) for x in uu])
k=np.argmax(P); print('Pmax',P[k],'u',uu[k],'R',uu[k]/i(uu[k]))
a=I1+I2; b=I1/U1+I2/U2; print('seg1 local: u',a/(2*b),'P',a*a/(4*b),'R',(a/(2*b))/(a/2))
print('seg2 local: u',U1/2,'P',I1*U1/4,'R',(U1/2)/(I1/2))
# P(R) の極大を R で数値走査
Rs=np.logspace(-2,2,4001); Pr=[]
for R in Rs:
    us=brentq(lambda x: x/R-i(x),0,U1); Pr.append(us*us/R)
Pr=np.array(Pr); loc=[j for j in range(1,len(Rs)-1) if Pr[j]>Pr[j-1] and Pr[j]>Pr[j+1]]
print('local maxima in R:',[(Rs[j],Pr[j]) for j in loc])

# ---- new (4): switching of the optimal operating point vs I2 ----
I1s,I2s,U1s,U2s=sp.symbols('I1 I2 U1 U2',positive=True)
P1=(I1s+I2s)**2/(4*(I1s/U1s+I2s/U2s)); P2=I1s*U1s/4
print('P2-P1 numerator factor:',sp.factor(sp.simplify((P2-P1)*4*(I1s/U1s+I2s/U2s))))
thr=sp.solve(sp.Eq(P1,P2),I2s); print('thresholds I2:',thr)
r=sp.symbols('r',positive=True)
print('(r-2)-(1-2/r) =',sp.factor((r-2)-(1-2/r)))
R1_thr=sp.simplify((1/(I1s/U1s+I2s/U2s)).subs(I2s,I1s*(U1s/U2s-2)))
print('R1 at threshold * I1/U1 =',sp.factor(sp.simplify(R1_thr*I1s/U1s)))
# numeric brute force: global optimum segment as I2 varies (U1=3, U2=0.5, I1=0.4) -> switch at 1.6
def best(I2v):
    def ii(x): return I1*max(0,1-x/U1)+I2v*max(0,1-x/U2)
    uu=np.linspace(0,U1,300001); P=uu*np.array([ii(x) for x in uu]); k=np.argmax(P)
    return uu[k],P[k],uu[k]/ii(uu[k])
for I2v in [1.2,1.55,1.65,3.0]:
    print(' I2=%.2f -> u*=%.3f P=%.4f R=%.3f'%((I2v,)+best(I2v)))

# 登録した答えとの照合（エネルギーが一様に分布した電子を1個ずつ数えて電流を出す。答えの折れ線の式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_r=lambda x,n: float(f'{x:.{n-1}e}')
_k=(np.arange(200000)+.5)/200000                               # 垂直成分のエネルギー÷最大値
def _cur(v,Is,Us):                                            # P の手前で止まらない（K−eu>0）電子の割合×全部届いたときの電流
    return sum(I_*(len(_k)-np.searchsorted(_k*U_,v,side='right'))/len(_k) for I_,U_ in zip(Is,Us))
_Is=(.40,1.20); _Us=tuple(1.24e3/l-2.0 for l in (248,496)); _g=lambda v:_cur(v,_Is,_Us)
_us=[brentq(lambda v:v-R_*_g(v),0,_Us[0],xtol=1e-9) for R_ in (1.,3.)]     # MΩ×μA＝V
check(__file__, [('3','R=1.0 MΩ のときの u',_r(_us[0],2)),('3','R=3.0 MΩ のときの u',_r(_us[1],2))], tol=1e-9)
print('丸める前の u',_us)
_sl=lambda a,b:(_g(a)-_g(b))/(b-a)                              # 区間の傾き（下がる向き正）
_s1,_s2=_sl(.1,.4),_sl(1.,2.5)
_one=lambda v:_cur(v,_Is[:1],_Us[:1])                           # λ1 だけ
_zero=lambda f:_r(brentq(lambda v:f(v)-1e-9,.6,4,xtol=1e-7),3)  # 電流が 0 になる電圧
_kink=brentq(lambda v:_g(v)-_one(v)-1e-9,.01,2,xtol=1e-7)       # λ2 の電子が届かなくなる電圧
_tex=[('1 i(1.1 V)/I1',_one(1.1)/.4,1-1.1/3.0,2e-5),('1 i=0 になる u',_zero(_one),3.0,1e-9),('2 折れ点',_r(_kink,2),.50,1e-9),
      ('2 切片1',_r(_g(.1)+.1*_s1,3),1.60,1e-9),('2 傾き1',_r(_s1,3),2.53,1e-9),('2 切片2',_r(_g(1.)+_s2,2),.40,1e-9),
      ('2 傾き2',_r(_s2,3),.133,1e-9),('2 i=0 になる u',_zero(_g),3.0,1e-9)]
# (4) 電力 u·i の最大の位置を、u の全体の走査で探す（極大の公式は使わない）
def _best(I2_,I1_,Us):
    uu=np.linspace(0,Us[0],60001); p=uu*(I1_*np.clip(1-uu/Us[0],0,1)+I2_*np.clip(1-uu/Us[1],0,1)); j=int(np.argmax(p))
    return uu[j],p[j],uu[j]**2/p[j]                             # 電圧、電力、R＝u²/P
for _I1,_U1,_U2 in [(.40,3.0,.50),(.73,2.9,1.13)]:
    _UU=(_U1,_U2)
    for _v in (.2,_U2*1.2): assert abs(_I1*max(0,1-_v/_U1)+.9*max(0,1-_v/_U2)-_cur(_v,(_I1,.9),_UU))<2e-5   # 走査で使う i は電子の数えあげと同じ
    _hi=[_best(q_,_I1,_UU)[0]>_U2 for q_ in np.linspace(.01,8*_I1,120)]
    assert _hi[0] and not _hi[-1] and sum(a!=b for a,b in zip(_hi,_hi[1:]))==1     # 切り替わりは1回だけ
    _lo,_up=.01,8*_I1
    for _ in range(26):
        _md=(_lo+_up)/2
        if _best(_md,_I1,_UU)[0]>_U2: _lo=_md
        else: _up=_md
    _A,_B=_best(_lo-1e-6,_I1,_UU),_best(_up+1e-6,_I1,_UU)       # 境目の直前と直後
    _tex+=[('4 境目の I2',_lo,_I1*(_U1/_U2-2),1e-5),('4 境目の前の電力',_A[1],_I1*_U1/4,1e-5),('4 境目の後の電力',_B[1],(_I1+_up)**2/(4*(_I1/_U1+_up/_U2)),1e-5),
           ('4 境目の前の R',_A[2],_U1/_I1,1e-3),('4 境目の後の R',_B[2],1/(_I1/_U1+_up/_U2),1e-3)]
    assert _A[2]>2*_B[2] and _A[0]>_U2>_B[0]                    # R は不連続に小さくなる
for _m,_c,_a,_t in _tex: assert abs(_c-_a)<=_t*abs(_a), (_m,_c,_a)
print('PHY-PHO-006：記述の式',len(_tex),'個と一致')

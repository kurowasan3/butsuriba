# Q193-1 正方形の頂点の陽電子2個・陽子2個：放す順番と最終速度（質量比による時間スケール分離）
import numpy as np
from scipy.integrate import solve_ivp
k=e=a=1.0; m=1.0; M=1836.15
q=np.ones(4); mass=np.array([m,M,m,M])   # 0:A(e+),1:B(p),2:C(e+),3:D(p)
pos0=np.array([[0,a],[a,a],[a,0],[0,0]],float)
def rhs(t,s,free):
    x=s[:8].reshape(4,2); v=s[8:].reshape(4,2); acc=np.zeros((4,2))
    for i in range(4):
        if not free[i]: continue
        for j in range(4):
            if i!=j:
                d=x[i]-x[j]; acc[i]+=k*q[i]*q[j]*d/np.linalg.norm(d)**3/mass[i]
    vv=v*np.array(free)[:,None]
    return np.concatenate([vv.ravel(),acc.ravel()])
def U(x):
    s=0
    for i in range(4):
        for j in range(i+1,4): s+=k/np.linalg.norm(x[i]-x[j])
    return s
U0=U(pos0); print('U0',U0,' theory',(4+np.sqrt(2)))
th_e=np.sqrt(2*(2+np.sqrt(2)/4)/m); th_p=np.sqrt(2*(np.sqrt(2)/4)/M)
# シナリオ1：同時に放す（長時間積分）
s=solve_ivp(rhs,[0,4e5],np.concatenate([pos0.ravel(),np.zeros(8)]),args=([1,1,1,1],),rtol=1e-10,atol=1e-12,method='DOP853')
x=s.y[:8,-1].reshape(4,2); v=s.y[8:,-1].reshape(4,2)
KE=0.5*mass*np.sum(v**2,1); print('sim1 KE e+',KE[0],KE[2],' p',KE[1],KE[3],' remaining U',U(x))
ve=np.linalg.norm(v[0]); vp=np.linalg.norm(v[1])
print(' v_e/theory',ve/th_e,' v_p/theory',vp/th_p, ' sqrt(m/M)=',np.sqrt(m/M))
# シナリオ2：陽電子を固定して陽子だけ放す → 十分遠くへ → 陽電子を放す
s2=solve_ivp(rhs,[0,4e5],np.concatenate([pos0.ravel(),np.zeros(8)]),args=([0,1,0,1],),rtol=1e-10,atol=1e-12,method='DOP853')
st=s2.y[:,-1].copy()
s3=solve_ivp(rhs,[0,4e3],st,args=([1,1,1,1],),rtol=1e-10,atol=1e-12,method='DOP853')
v=s3.y[8:,-1].reshape(4,2); x=s3.y[:8,-1].reshape(4,2); KE=0.5*mass*np.sum(v**2,1)
print('sim2 KE e+',KE[0],' p',KE[1],' remaining U',U(x))
print(' theory: e+ each',np.sqrt(2)/4,' p each',2+np.sqrt(2)/4)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
def _pairs(z,sel):                      # 正方形の頂点の座標から，組ごとの位置エネルギーの和（A,C＝陽電子 0,2，B,D＝陽子 1,3）
    P=pos0*z['a']; return sum(z['k']*z['e']**2/np.linalg.norm(P[i]-P[j]) for i in range(4) for j in range(i+1,4) if sel(i,j))
_first=lambda z,pt:_pairs(z,lambda i,j:i%2==pt or j%2==pt)      # 先に飛び去る種類が関わる組（相手は止まっている）
_last=lambda z,pt:_pairs(z,lambda i,j:i%2==pt and j%2==pt)      # 後に残る種類どうしの組
_sp=lambda U,mu:(2*(U/2)/mu)**.5                                # 2個で等分
def _tt(mu):                            # 力 1 で静止から距離 1 動く時間（運動方程式を積分）
    ev=lambda t,y:y[0]-1; ev.terminal=True
    return solve_ivp(lambda t,y:[y[1],1/mu],[0,1e4],[0,0],events=ev,rtol=1e-10,atol=1e-12).t_events[0][0]
_vals=[{'k':2.1,'e':.7,'a':1.3,'m':.31,'M':560.},{'k':.8,'e':1.9,'a':.6,'m':1.7,'M':3100.}]
check(__file__, [('1','t_p/t_e',lambda z:_tt(z['M'])/_tt(z['m'])),
                 ('2','v',lambda z:_sp(_first(z,0),z['m'])), ('2','V',lambda z:_sp(_last(z,1),z['M'])),
                 ('3',"v'",lambda z:_sp(_last(z,0),z['m'])), ('3',"V'",lambda z:_sp(_first(z,1),z['M'])),
                 ('4','(2)の値の(3)の値に対する比',lambda z:_first(z,0)/_last(z,0))], vals=_vals)
_tex=[('4 総和(2)',lambda z:_first(z,0)+_last(z,1),lambda z:(4+2**.5)*z['k']*z['e']**2/z['a']),      # 記述欄の式（名前、計算、答え）
      ('4 総和(3)',lambda z:_first(z,1)+_last(z,0),lambda z:(4+2**.5)*z['k']*z['e']**2/z['a'])]
for _n,_c,_f in _tex:
    for _z in _vals: assert abs(_c(_z)/_f(_z)-1)<1e-6, _n
assert round(1840**.5)==43 and round(1+4*2**.5,1)==6.7
# 近似しない数値積分（M/m=1836）：ずれは √(m/M)=0.023 より小さい
_z=dict(k=1.,e=1.,a=1.,m=m,M=M); _tol=np.sqrt(m/M)
assert abs(ve/_sp(_first(_z,0),m)-1)<2e-3 and abs(vp/_sp(_last(_z,1),M)-1)<2e-3
assert abs(np.linalg.norm(v[0])/_sp(_last(_z,0),m)-1)<2e-3 and abs(np.linalg.norm(v[1])/_sp(_first(_z,1),M)-1)<2e-3
_rat=(ve/np.linalg.norm(v[0]))**2; print('KE比（数値積分）',_rat); assert abs(_rat/(1+4*2**.5)-1)<3e-3<_tol
assert abs(m*ve**2+M*vp**2-U0)<1e-3 and abs(KE.sum()-U0)<1e-3 and abs(U0-(4+2**.5))<1e-9

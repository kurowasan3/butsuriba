# O20101-1 : 円筒内のばねで打ち上げる円板（はかりの読みの時間平均・摩擦域での終状態）
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
g,w,M,m,al=9.8,3.0,2.0,1.0,0.3
k=m*w**2; D=(1+np.sqrt(2))*g/w**2
def f(t,y):
    x,v=y
    F=-m*g+(k*(-x) if x<0 else 0.0)
    return [v,F/m]
def up0(t,y): return y[0]
up0.direction=1
s=solve_ivp(f,(0,30),[-D,0],events=up0,rtol=1e-12,atol=1e-12,max_step=0.002,dense_output=True)
tl=s.t_events[0]; vl=s.y_events[0][:,1]
print('leave times',tl[:3],' speed',vl[:3],' theory g/w=',g/w)
T=tl[1]-tl[0]; print('period',T,' theory',(1.5*np.pi+2)/w)
print('first leave time',tl[0],' theory 3pi/(4w)=',3*np.pi/(4*w))
# はかりの読み: N = M g + k*max(-x,0)
tt=np.linspace(tl[0],tl[1],400001); xx=s.sol(tt)[0]
N=M*g+k*np.clip(-xx,0,None)
print('avg N',np.trapezoid(N,tt)/T,' (M+m)g=',(M+m)*g,'  max N',N.max(),' theory',M*g+(1+np.sqrt(2))*m*g)
print('max height',s.sol(np.linspace(tl[0],tl[1],200001))[0].max(),' theory g/(2w^2)=',g/(2*w**2))
# 摩擦あり (x>0 で一定の摩擦 al*m*g)
def f2(t,y):
    x,v=y
    F=-m*g+(k*(-x) if x<0 else 0.0)
    if x>0: F+= -np.sign(v)*al*m*g
    return [v,F/m]
s2=solve_ivp(f2,(0,60),[-D,0],events=up0,rtol=1e-11,atol=1e-12,max_step=0.001,dense_output=True)
v=s2.y_events[0][:,1]
print('leave speeds',v[:4],' ratio^2',(v[1:4]/v[:3])**2,' theory',(1-al)/(1+al))
tt=np.linspace(s2.t_events[0][0],s2.t_events[0][1],200001); xs=s2.sol(tt)[0]
print('h1',xs.max(),' theory',(g/w)**2/(2*g*(1+al)))
# 最終状態: 振幅 g/w^2, 最下点 -2g/w^2
tt=np.linspace(50,60,200001); xs=s2.sol(tt)[0]; print('late min',xs.min(),' theory',-2*g/w**2,' late max',xs.max())
print('heat total theory m g^2/(2w^2)=',m*g**2/(2*w**2), ' energy diff from sim:',0.5*m*0**2)
E=lambda x,vv: 0.5*m*vv**2+m*g*x+0.5*k*min(x,0)**2
yl=s2.sol(59.0); print('E_init',E(-D,0),' E_late',E(yl[0],yl[1]),' diff',E(-D,0)-E(yl[0],yl[1]))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_g,_w,_M,_m,_a,_t,_x=sp.symbols('g omega M m alpha t x',positive=True); _X=sp.symbols('_X',real=True); _kk=_m*_w**2
_vals=[{_g:9.8,_w:3.7,_M:2.3,_m:.9,_a:.27}, {_g:9.8,_w:6.1,_M:.8,_m:1.7,_a:.62}]
_x0=-(1+sp.sqrt(2))*_g/_w**2; _xc=sp.solve(-_kk*_X-_m*_g,_X)[0]
_xt=_xc+(_x0-_xc)*sp.cos(_w*_t)                              # ばねに接している間
_xl=sp.solve(-_kk*_X,_X)[0]                                  # 軽いばねが円板を押す力 -kx が 0 になる位置
_th=sp.acos(sp.simplify((_xl-_xc)/(_x0-_xc))); _tl=_th/_w; _v1=sp.simplify(sp.diff(_xt,_t).subs(_t,_tl))
_tf=2*_v1/_g; _T=2*_tl+_tf                                   # 接触（おりて，のぼる）＋投げ上げ
_av=sp.simplify((2*sp.integrate(_M*_g-_kk*_xt,(_t,0,_tl))+_M*_g*_tf)/_T)
_rd=lambda acc: (_M+_m)*_g+_m*acc                            # 全体の運動方程式：読み－全重力＝m×(円板の加速度)
_au,_ad=(-_m*_g-_a*_m*_g)/_m,(-_m*_g+_a*_m*_g)/_m            # x>0 での加速度（上昇中，下降中）
_vn,_hn=[_v1],[]                                             # 離れる速さ → 最高点 → もどる速さ（接触中は損失なし）
for _i in range(5): _hn.append(_vn[-1]**2/(2*-_au)); _vn.append(sp.sqrt(2*-_ad*_hn[-1]))
_lo,_hi=sorted(sp.solve(_m*_g*_X+_kk*_X**2/2,_X),key=lambda z: z.subs(_vals[0]))      # 終わりの運動：x=0 で速さ 0
check(__file__, [('1','離れる位置 x',_xl), ('3','最大値',sp.simplify(_M*_g-_kk*_x0)), ('3','最小値',_M*_g-_kk*_xl), ('3','時間平均',_av),
                 ('4','上昇中',_rd(_au)), ('4','下降中',_rd(_ad)), ('6','はかりの読みの最大値',_M*_g-_kk*_lo)], vals=_vals)
_q=(1-_a)/(1+_a); _ht=2*_a*_m*_g*_hn[0]/(1-(_vn[1]/_vn[0])**2)      # 摩擦熱 2αmg h_n の和（等比級数）
_tex=[('1 v',_v1,_g/_w), ('1 最高点',_v1**2/(2*_g),_g/(2*_w**2)), ('2 T',_T,(3*sp.pi/2+2)/_w), ('6 熱',_ht,_m*_g**2/(2*_w**2)), ('6 熱（エネルギー）',_m*_v1**2/2,_m*_g**2/(2*_w**2)),
      ('6 下端',_lo,-2*_g/_w**2), ('6 上端',_hi,0), ('6 中心',(_lo+_hi)/2,-_g/_w**2), ('6 振幅',(_hi-_lo)/2,_g/_w**2)]
_tex+=[(f'5 v{_i+1}',_vn[_i],_g/_w*_q**sp.Rational(_i,2)) for _i in range(5)]+[(f'5 h{_i+1}',_hn[_i],_g/(2*(1+_a)*_w**2)*_q**_i) for _i in range(5)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_nv={_g:g,_w:w,_M:M,_m:m,_a:al}; _h1=s2.sol(np.linspace(s2.t_events[0][0],s2.t_events[0][1],20001))[0].max()
_numc=[('v',vl[0],_v1.subs(_nv),1e-6), ('T',T,_T.subs(_nv),1e-6), ('平均',np.trapezoid(N,np.linspace(tl[0],tl[1],400001))/T,_av.subs(_nv),1e-6), ('最小',N.min(),(_M*_g-_kk*_xl).subs(_nv),1e-6), ('最大',N.max(),(_M*_g-_kk*_x0).subs(_nv),1e-6),
       ('h1',_h1,_hn[0].subs(_nv),1e-5), ('下端',xs.min(),_lo.subs(_nv),1e-4), ('熱',E(-D,0)-E(yl[0],yl[1]),_ht.subs(_nv),1e-4)]
_numc+=[(f'v{_i+1}',v[_i],_vn[_i].subs(_nv),1e-5) for _i in range(4)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）
assert abs(xs.max())<1e-4                                    # 終わりの最高点は自然長

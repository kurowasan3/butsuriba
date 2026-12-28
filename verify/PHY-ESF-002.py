import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
k,q,Q,F0,m,v0=sp.symbols('k q Q F0 m v0',positive=True)
rs=sp.sqrt(k*q*Q/F0); U=k*q*Q/rs
print('U_s=',sp.simplify(U))
v1=sp.sqrt(v0**2-2*U/m)
u=v1/2
rmin=k*q*Q/(U+sp.Rational(1,2)*m*v1**2-sp.Rational(1,2)*(2*m)*u**2)
print('rmin=',sp.simplify(rmin), ' target', sp.simplify(rmin-4*k*q*Q/(2*sp.sqrt(F0*k*q*Q)+m*v0**2)))
va,vb=sp.symbols('va vb',real=True)
sol=sp.solve([sp.Eq(m*va+m*vb,m*v1),sp.Eq(m*va**2/2+m*vb**2/2,m*v1**2/2+U)],[va,vb],dict=True)
for s_ in sol: print({kk:sp.simplify(vv) for kk,vv in s_.items()})
# numeric: k=q=Q=m=1, F0=1 -> rs=1, U=1; v0=2
K=1.0;F=1.0;M=1.0;V0=2.0
rs_=np.sqrt(K/F)
def phase1(t,y):
    xa,va_=y; r=0-xa; return [va_,-K/r**2/M]
ev=lambda t,y: (0-y[0])-rs_; ev.terminal=True; ev.direction=-1
s1=solve_ivp(phase1,[0,1e3],[-200,-np.sqrt(V0**2+2*K/200)],events=ev,rtol=1e-11,atol=1e-12)
# start far: energy matched so speed at infinity = V0; note va positive toward B
s1=solve_ivp(phase1,[0,1e3],[-200,np.sqrt(V0**2-2*K/200)],events=ev,rtol=1e-11,atol=1e-12)
xa,va1=s1.y_events[0][0]; print('released? v1 num',va1,' theory',np.sqrt(V0**2-2*1/1))
def phase2(t,y):
    xa,va_,xb,vb_=y; r=xb-xa; f=K/r**2; return [va_,-f/M,vb_,f/M]
s2=solve_ivp(phase2,[0,2e4],[xa,va1,0,0],rtol=1e-11,atol=1e-12,max_step=1)
r=s2.y[2]-s2.y[0]
print('rmin num',r.min(),' theory',4/(2+4))
print('final va,vb num',s2.y[1][-1],s2.y[3][-1],' theory',(np.sqrt(2)-np.sqrt(6))/2,(np.sqrt(2)+np.sqrt(6))/2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{k:1.3,q:.7,Q:.45,F0:2.6,m:.38,v0:4.1}, {k:.8,q:2.1,Q:1.7,F0:.9,m:2.3,v0:2.2}]
_d,U0=sp.symbols('_d U_0',positive=True)
for _v in _vals: _v[U0]=float(sp.sqrt(k*q*Q*F0).subs(_v))
_rs=sp.solve(sp.Eq(k*q*Q/_d**2,F0),_d)[0]                    # 押す力が F0 になる距離
_Us=sp.integrate(k*q*Q/_d**2,(_d,_rs,sp.oo))                 # そこまでの位置エネルギー
_v1=sp.solve(sp.Eq(m*v0**2/2,m*_d**2/2+_Us),_d)[0]
def _run(v,V0,clasp=True):                                   # 運動方程式を実際に解く（留め具つき／なし）
    K,M=float((k*q*Q).subs(v)),v[m]; F_=v[F0]; r0=1e6*K/(M*V0**2); out={}
    ua=np.sqrt(V0**2-2*K/(M*r0))                              # 有限の距離から始める分の補正
    if not clasp: ua=V0*1.0; r0=1e7*K/(M*V0**2)
    y=[-r0,ua,0.,0.]; t0=0.; T=6*r0/V0; kw=dict(rtol=1e-11,atol=1e-13)
    if clasp:
        hit=lambda t,y: K/y[0]**2-F_; hit.terminal=True; hit.direction=1
        back=lambda t,y: y[1]; back.terminal=True; back.direction=-1
        s_=solve_ivp(lambda t,y:[y[1],-K/y[0]**2/M],[0,T],y[:2],events=[hit,back],**kw)
        if not len(s_.t_events[0]): return None               # 外れずに戻る
        y=[*s_.y[:,-1],0.,0.]; out['rs'],out['v1']=-y[0],y[1]
    mn=lambda t,y: y[3]-y[1]; mn.direction=1
    f=lambda t,y:[y[1],-K/(y[2]-y[0])**2/M,y[3],K/(y[2]-y[0])**2/M]
    s_=solve_ivp(f,[0,T],y,events=mn,**kw); z=s_.y[:,-1]; ye=s_.y_events[0][0]
    out['rmin']=ye[2]-ye[0]; out['p']=M*(z[1]+z[3])
    c=(z[1]+z[3])/2; w=np.sqrt((z[3]-z[1])**2+4*K/(M*(z[2]-z[0])))   # 残りの位置エネルギーを相対運動に渡す
    out['va'],out['vb']=c-w/2,c+w/2; return out
_R=[_run(_v,_v[v0]) for _v in _vals]; _N=[_run(_v,_v[v0],False) for _v in _vals]
# 保存則からの計算（外れた後：運動量とエネルギー。留め具なし：初めから）
_c,_w=_v1/2,sp.sqrt(_v1**2+4*_Us/m)                           # 重心の速度、無限遠での相対速さ（換算質量 m/2）
_rm=k*q*Q/(_Us+m*_v1**2/4)
_free=sorted(sp.solve([va+vb-v0,va**2+vb**2-v0**2],[va,vb]),key=lambda t: t[0].subs(v0,1))[0]   # B が前に出る解
check(__file__, [('2','v_1',_v1), ('3','r_min',_rm), ('4','Aの速度',_c-_w/2), ('4','Bの速度',_c+_w/2), ('5','Aの速度',_free[0])], vals=_vals)
_tex=[('1 rs',_rs,sp.sqrt(k*q*Q/F0)), ('1 v0の境',sp.sqrt(2*_Us/m),sp.sqrt(2*U0/m))]
for _n,_a,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _v in _vals: assert _ok(sp.sympify(_f).subs(_v),sp.sympify(_a).subs(_v)), _n
for _v,_r,_n in zip(_vals,_R,_N):        # 数値積分と比べる
    for _key,_a in [('rs',_rs),('v1',_v1),('rmin',_rm),('va',_c-_w/2),('vb',_c+_w/2)]: assert _ok(_r[_key],_a.subs(_v),1e-5), _key
    assert _r['va']<0<_r['vb']                                                 # A は −x 向きに戻る
    assert abs(_n['va'])<1e-5*_v[v0] and _ok(_n['vb'],_v[v0],1e-5)             # 留め具なし：A は止まる
    assert _r['p']<_n['p'] and _ok(_r['va']**2+_r['vb']**2,_v[v0]**2,1e-5)     # 運動量は減り、力学的エネルギーは同じ
    _b=float(sp.sqrt(2*_Us/m).subs(_v)); assert _run(_v,.99*_b) is None and _run(_v,1.01*_b)['va']<0   # 境の前後

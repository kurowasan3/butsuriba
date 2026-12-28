# Q071-1: charged beads on parallel rods: pass or reflect
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m,M,k,q,Q,d,v0,u=sp.symbols('m M k q Q d v0 u',positive=True)
mu=m*M/(m+M)
vc=sp.sqrt(2*k*q*Q/(mu*d)); print('v_c',sp.simplify(vc))
# reflect solution
va,vb=sp.symbols('va vb')
sols=sp.solve([sp.Eq(m*va+M*vb,m*v0),sp.Eq(m*va**2+M*vb**2,m*v0**2)],[va,vb]); print('final solutions',sols)
rmin=sp.solve(sp.Eq(sp.Rational(1,2)*mu*v0**2,k*q*Q/u),u)[0]; print('r_min (reflect)',sp.simplify(rmin))
# M max speed in pass case at alignment
urel=sp.sqrt(v0**2-vc**2); VB=sp.simplify(m*(v0-urel)/(m+M)); print('VB max (pass)',VB)
# twist: m=M/3, VBmax=v0/8 -> v0 in units of vc
w=sp.symbols('w',positive=True)
print('v0/vc',sp.solve(sp.Eq((v0-sp.sqrt(v0**2-w**2))/4,v0/8),v0))
# numerical simulation
def run(mn,Mn,kqQ,dn,v0n):
    def f(t,y):
        xa,xb,va_,vb_=y; dx=xa-xb; r3=(dx*dx+dn*dn)**1.5; F=kqQ*dx/r3
        return [va_,vb_,F/mn,-F/Mn]
    X0=-4000.0
    r=solve_ivp(f,[0,16000/v0n],[X0,0,v0n,0],rtol=1e-11,atol=1e-12,dense_output=True,max_step=0.5/v0n)
    va_,vb_=r.y[2,-1],r.y[3,-1]; sep=np.sqrt((r.y[0]-r.y[1])**2+dn**2)
    return va_,vb_,sep.min(),r.y[3].max()
mn,Mn,kqQ,dn=1.0,3.0,1.0,1.0
vcn=np.sqrt(2*kqQ*(mn+Mn)/(mn*Mn*dn)); print('vc num',vcn)
for v in [0.6*vcn,0.95*vcn,2/np.sqrt(3)*vcn,1.5*vcn]:
    va_,vb_,smin,vbmax=run(mn,Mn,kqQ,dn,v)
    print(f'v0/vc={v/vcn:.4f} final va/v0={va_/v:.5f} vb/v0={vb_/v:.5f} rmin={smin:.5f} (formula reflect {2*kqQ*(mn+Mn)/(mn*Mn*v*v):.5f}) vbmax/v0={vbmax/v:.5f} (pass formula {(mn*(v-np.sqrt(max(v*v-vcn*vcn,0)))/(mn+Mn))/v:.5f})')
# finite start distance correction: start at 200d, energy kqQ/200 small vs ; ok

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
def _N(s): return [float(s[m]),float(s[M]),float(s[k]*s[q]*s[Q]),float(s[d]),float(s[v0])]
def _state(mn,Mn,v,U,passing):          # 位置エネルギーが U のときの A，B の速度：運動量と力学的エネルギーの保存だけから（vA−vB の符号で枝を選ぶ）
    # vA=(mn v−Mn w)/mn を入れた w（B の速度）の2次方程式
    r=np.roots([Mn*Mn/mn+Mn,-2*Mn*v,2*U]); assert np.allclose(r.imag,0)
    c=[((mn*v-Mn*w)/mn,w) for w in r.real]; c.sort(key=lambda p:p[0]-p[1]); return c[1] if passing else c[0]
def _ulost(mn,Mn,v):                    # 相対速度が 0（vA=vB）になるときの位置エネルギー
    V=mn*v/(mn+Mn); return mn*v*v/2-(mn+Mn)*V*V/2
def _vc(s):
    mn,Mn,C,dn,_=_N(s); return brentq(lambda v:_ulost(mn,Mn,v)-max(C/np.hypot(x,dn) for x in np.linspace(-5*dn,5*dn,101)),1e-6,1e4,xtol=1e-13)
def _vbmax(s,ratio):                    # v0=ratio·vc のとき，途中の B の速さの最大と，そのときの A−B のずれ
    mn,Mn,C,dn,_=_N(s); v=ratio*_vc(s); X=np.linspace(-8*dn,8*dn,161)
    w=[abs(_state(mn,Mn,v,C/np.hypot(x,dn),True)[1]) for x in X]; j=int(np.argmax(w)); return w[j],X[j],v
_base=[{m:1.3,M:.7,k:2.1,q:.6,Q:1.9,d:.8},{m:.45,M:2.6,k:1.4,q:1.7,Q:.35,d:1.9}]
_vals=[{**s,v0:rr*_vc({**s,v0:1}),'v_c':_vc({**s,v0:1})} for s,rr in zip(_base,(1.37,1.08))]
def _v4(s):                             # (4) M=3m で B の最大の速さが v0/8 になる v0 を，跳ね返りも含めて走査で全部さがす
    t={**s,M:3*s[m]}; f=lambda rr:(_vbmax(t,rr)[0]/_vbmax(t,rr)[2] if rr>1 else _state(t[m],t[M],1,0,False)[1])-1/8
    g=np.concatenate([np.linspace(.05,.999,20),np.linspace(1.0001,6,40)]); y=[f(x) for x in g]
    z=[brentq(f,g[i],g[i+1],xtol=1e-12) for i in range(len(g)-1) if g[i]>1 and y[i]*y[i+1]<0]
    assert len(z)==1 and min(y[:20])>.37; return z[0]*s['v_c']
check(__file__, [('1','v_c',_vc), ('2','Aの速度',lambda s:_state(s[m],s[M],s[v0],0,False)[0]), ('2','Bの速度',lambda s:_state(s[m],s[M],s[v0],0,False)[1]),
                 ('3','Aの速度',lambda s:_state(s[m],s[M],s[v0],0,True)[0]), ('3','Bの速度',lambda s:_state(s[m],s[M],s[v0],0,True)[1]),
                 ('3','Bの速さの最大値',lambda s:_vbmax(s,s[v0]/s['v_c'])[0]), ('4','v_0',_v4)], vals=_vals)
assert all(_vbmax(s,s[v0]/s['v_c'])[1]==0 for s in _vals)           # 最大は真横を通る瞬間
def _rmin(s):
    mn,Mn,C,dn,v=_N(s); return brentq(lambda r:C/r-_ulost(mn,Mn,v),1e-9,1e9,xtol=1e-14)
_tex=[('2 rmin',_rmin,lambda s:2*s[k]*s[q]*s[Q]*(s[m]+s[M])/(s[m]*s[M]*s[v0]**2))]    # 記述欄の式（名前、計算、答え）
for _n,_c,_f in _tex:
    for _s in _vals: assert abs(_c(_s)/_f(_s)-1)<1e-6, _n
# 運動方程式の数値積分（はじめの距離が有限なので，その分だけずれる）
def _sim(s,rr,X0=3000.):
    mn,Mn,C,dn,_=_N(s); v=rr*s['v_c']; X0*=dn
    def f(t,y): x=y[0]-y[1]; F=C*x/(x*x+dn*dn)**1.5; return [y[2],y[3],F/mn,-F/Mn]
    end=lambda t,y:abs(y[0]-y[1])-1.01*X0; end.terminal=True; end.direction=1
    r=solve_ivp(f,[0,1e3*X0/v],[-X0,0,v,0],events=end,rtol=1e-10,atol=1e-11,method='DOP853',dense_output=True); assert r.status==1
    j=int(np.argmin(abs(r.y[0]-r.y[1]))); T=np.linspace(r.t[max(j-8,0)],r.t[min(j+8,len(r.t)-1)],20001); Y=r.sol(T); x=Y[0]-Y[1]
    return r.y[2,-1]/v,r.y[3,-1]/v,np.hypot(x,dn).min(),max(abs(Y[3]).max(),abs(r.y[3]).max())/v,r.y[0,-1]>r.y[1,-1],x[np.argmax(Y[3])]/dn
for _s in _vals:
    _m,_M=_s[m],_s[M]
    for _rr in (.4,.9,.99,1.01,1.15,2.):
        _a,_b,_r,_w,_p,_x=_sim(_s,_rr); _t={**_s,v0:_rr*_s['v_c']}
        assert _p==(_rr>1)                                           # すれ違うかどうかの境は v_c
        _ea,_eb=_state(_m,_M,1,0,_rr>1); assert abs(_a-_ea)<2e-3 and abs(_b-_eb)<2e-3,(_rr,_a,_ea)
        if _rr<1: assert abs(_r/_rmin(_t)-1)<3e-3 and _r>_s[d] and abs(_w-_eb)<2e-3
        else: assert abs(_w-_vbmax(_s,_rr)[0]/_t[v0])<3e-2*_w and abs(_x)<1e-2
_h=_sim({**_vals[0],M:3*_vals[0][m],'v_c':_vc({**_vals[0],M:3*_vals[0][m]})},2/3**.5); assert _h[4] and abs(_h[3]-1/8)<1e-3
assert [abs(_state(1,3,1,0,p)[1]-.5)<1e-9 for p in (False,True)]==[True,False]     # 終わりの B の速さ v0/2 は跳ね返りだけ（v0 によらない）

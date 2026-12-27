# O20091-1 : 床と衝突するばね振り子の衝突間隔から e と床の位置を逆算
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
w,d,h,u,e=sp.symbols('omega d h u e',positive=True)
T=2*sp.pi/w
dt=lambda uu: 2/w*(sp.pi-sp.atan(uu/(w*d)))
u1=sp.solve(sp.Eq(dt(u),2*T/3),u); u2=sp.solve(sp.Eq(dt(u),3*T/4),u); print('u1',u1,' u2',u2)
ev=sp.simplify(u2[0]/u1[0]); print('e=',ev)
u0=u1[0]/ev; hs=sp.solve(sp.Eq(w**2*h**2,u0**2+w**2*d**2),d); print('d=',hs)
print('third interval /T:',sp.simplify(dt(u2[0]*ev)/T))
t1=(sp.pi-sp.acos(d/h))/w; print('t1 with d=h/sqrt10:',sp.simplify(t1.subs(d,h/sp.sqrt(10))), float((sp.pi-sp.atan(3))))
# 数値シミュレーション
wv,hv=1.0,1.0; dv=hv/np.sqrt(10); evv=1/np.sqrt(3)
def f(t,y): return [y[1],-wv**2*y[0]]
def hit(t,y): return y[0]+dv
hit.terminal=True; hit.direction=-1
y=[hv,0]; t0=0; times=[]
for i in range(8):
    s=solve_ivp(f,(t0,t0+50),y,events=hit,rtol=1e-12,atol=1e-13)
    tc=s.t_events[0][0]; yc=s.y_events[0][0]; times.append(tc)
    y=[-dv+1e-12, -evv*yc[1]]; t0=tc
Tn=2*np.pi/wv
print('t1=',times[0],' theory',(np.pi-np.arctan(3))/wv)
print('intervals/T:',[round((b-a)/Tn,6) for a,b in zip(times,times[1:])])
print('energy lost frac (h^2-d^2)/h^2 =',(hv**2-dv**2)/hv**2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
from scipy.optimize import brentq
_k,_T=sp.symbols('k T',positive=True); _p=sp.symbols('_p',positive=True)
_vals=[{w:3.7,d:.23,u:1.1,h:.81,_k:14.,_T:2*np.pi/3.7}, {w:1.9,d:.64,u:.52,h:1.7,_k:5.3,_T:2*np.pi/1.9}]
_y=lambda p,r: -np.cos(p)+r*np.sin(p)+1                      # 衝突後の運動 x=-d cos p+(u/ω) sin p が床 -d にある条件（÷d，p=ωt，r=u/(ωd)）
_back=lambda r: brentq(_y,np.pi+1e-9,2*np.pi-1e-9,args=(r,),xtol=1e-14)   # 次に床へもどる位相
_r=lambda p: sp.simplify((sp.cos(p)-1)/sp.sin(p))            # 同じ条件を r について解いたもの（間隔から速さを求める）
_r1,_r2=_r(2*sp.pi*sp.Rational(2,3)),_r(2*sp.pi*sp.Rational(3,4))
_e=sp.simplify(_r2/_r1); _r0=_r1/_e                          # 1回目の衝突の直前の速さ ÷(ωd)
_d=sp.solve(sp.Eq(_k*h**2/2,_k*(_r0*_p)**2/2+_k*_p**2/2),_p)[0]    # はなした点から1回目の衝突までのエネルギー保存
_t1=brentq(lambda p: np.cos(p)+float(_d/h),0,np.pi,xtol=1e-14)   # h cos p=-d（÷h）
_i3=_back(float(_r2*_e))/(2*np.pi)                           # 3回目の直後の速さは，さらに e 倍
_loss=_k*h**2/2-_k*_d**2/2                                   # 最後は床の位置で速さ 0
check(__file__, [('1','時間',lambda q: _back(q[u]/(q[w]*q[d]))/q[w]), ('2','e',_e), ('2','d',_d),
                 ('3',1,lambda q: _i3*q[_T]), ('4','時刻',lambda q: _t1/q[w]), ('5','失われた力学的エネルギー',_loss)], vals=_vals)
_col=sum(float(_k*_d**2/2*(_r0*_e**_i)**2*(1-_e**2)/(_k*h**2)) for _i in range(40))      # 衝突ごとの損失 (1/2)k(rd)^2(1-e^2) の和（÷kh^2，r は毎回 e 倍）
_iv=np.diff(times)/Tn
_numc=[('t1',times[0],_t1/wv,1e-8), ('12',_iv[0],2/3,1e-6), ('23',_iv[1],3/4,1e-6), ('34',_iv[2],_i3,1e-6), ('衝突の損失の和',_col,_loss/(_k*h**2),1e-9)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）
assert all(a<b<1 for a,b in zip(_iv,_iv[1:]))                # 間隔は T に近づく（床にちょうど触れる振幅 d の単振動）
_rn=float(_r1)*float(_e)**40; assert abs(np.hypot(1,_rn)-1)<1e-12 and abs(_back(_rn)-2*np.pi)<1e-6      # 十分後の振幅 ÷d と周期

# P17-1: ホーマン遷移の出発時の惑星配置と帰りの待ち時間
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
C=sp.symbols('C',positive=True)
tH=sp.Rational(1,2)*((1+C)/2)**sp.Rational(3,2)        # 年
phi=sp.pi*(1-((1+C)/(2*C))**sp.Rational(3,2))            # 出発時に火星が先行する角
wE=2*sp.pi; wM=2*sp.pi/C**sp.Rational(3,2)
vA=sp.sqrt(2*C/(1+C))                                    # v_E 単位
print('vA/vE',vA, ' vB/vE', vA/C)
Cn=sp.Rational(152,100)
print('tH',float(tH.subs(C,Cn)),'phi deg',float(sp.deg(phi.subs(C,Cn))))
x=(2*sp.pi-2*wE*tH)
xm=float(x.subs(C,Cn))%(2*np.pi)
wait=xm/float((wE-wM).subs(C,Cn)); print('wait',wait,'total',2*float(tH.subs(C,Cn))+wait)
# 待ち時間 0 の条件
print('C0 =',sp.nsimplify(2**sp.Rational(5,3)-1), float(2**sp.Rational(5,3)-1), ' tH there', float(tH.subs(C,2**sp.Rational(5,3)-1)))
# 数値軌道計算で照合（GM=4pi^2 AU^3/yr^2）
GM=4*np.pi**2; c=1.52
def f(t,y):
    r=np.hypot(y[0],y[1]); return [y[2],y[3],-GM*y[0]/r**3,-GM*y[1]/r**3]
vE=2*np.pi; vAn=vE*np.sqrt(2*c/(1+c))
ev=lambda t,y:y[1]; ev.direction=-1; ev.terminal=True
s=solve_ivp(f,[1e-9,3],[1,0,0,vAn],events=ev,rtol=1e-12,atol=1e-12,first_step=1e-6)
tB=s.t[-1]; print('transfer time num',tB,'r at B',-s.y[0,-1])
ph=float(phi.subs(C,Cn)); thM=ph+2*np.pi/c**1.5*tB; print('Mars angle at arrival (deg, should be 180)',np.degrees(thM))
# 帰り: 到着 + wait に出発し，tH 後に地球が到着点にいるか
tdep=tB+wait; thMdep=ph+2*np.pi/c**1.5*tdep; thEarr=2*np.pi*(tdep+tB)
print('return mismatch (deg)',(np.degrees(thEarr-(thMdep+np.pi))+180)%360-180)

# 登録した答えとの照合（軌道は数値積分、惑星の位置は角度を時刻で追い、待ち時間と C は走査で探す）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq
_K=4*np.pi**2                                  # 地球の軌道半径 1、周期 1 年になる GM
_om=lambda a: brentq(lambda w:w*w*a-_K/a**2,1e-3,1e3,xtol=1e-14)               # 円軌道の角速度（運動方程式）
def _far(v):                                   # A を速さ v で出たときの（遠日点までの時間、遠日点の距離）
    e_=lambda t,y:y[0]*y[2]+y[1]*y[3]; e_.direction=-1; e_.terminal=True
    o=solve_ivp(f,[0,60],[1,0,0,v],method='DOP853',rtol=1e-11,atol=1e-12,events=e_); return o.t[-1],np.hypot(o.y[0,-1],o.y[1,-1])
def _go(c_):                                   # 遠日点が C になる速さを探す（公式を使わない）
    v=brentq(lambda v:_far(v)[1]-c_,_om(1)*1.0001,_om(1)*1.35,xtol=1e-12); return v/_om(1),_far(v)[0]
_dev=lambda a:(a+np.pi)%(2*np.pi)-np.pi        # 角のずれを −π〜π に
def _roots(F,x):                               # ずれが 0 になる x を総当たり（±π の飛びは除く）
    y=np.array([F(a) for a in x]); return [brentq(F,a,b,xtol=1e-11) for a,b,p,q in zip(x,x[1:],y,y[1:]) if p*q<0 and abs(p-q)<np.pi]
def _trip(c_,t,tw):                            # 出発時の地球を角 0 とし、帰り着く点と地球の角のずれ（行きに火星と会えば着いた点は π）
    return _dev(_om(1)*(2*t+tw)-(np.pi+_om(c_)*tw+np.pi))
_sig=lambda x,n: float(f'{x:.{n-1}e}')
_t4=_go(1.52)[1]; _p4=np.degrees(np.pi-_om(1.52)*_t4)                          # (4)
_w4=_roots(lambda w:_trip(1.52,_t4,w),np.linspace(0,6,1201)); assert abs(_trip(1.52,_t4,0))>.1   # 滞在 0〜6 年の解をすべて
_tg=1.414/2; _wg=(2-2*_tg)/(1-1/1.874); _pg=180*(1-1.414/1.874)                # 問題文の 1.414・1.874 を使った値
assert [_sig(x,2) for x in (_t4,_p4,_w4[0],2*_t4+_w4[0])]==[_sig(x,2) for x in (_tg,_pg,_wg,2*_tg+_wg)]
_cs=np.linspace(1.02,3.6,44); _tt=[_go(c_)[1] for c_ in _cs]                    # (5) 滞在 0 で地球に会える C を走査
_c5=[brentq(lambda c_:_trip(c_,_go(c_)[1],0),a,b,xtol=1e-9) for a,b,p,q in zip(_cs,_cs[1:],_tt,_tt[1:])
     if _trip(a,p,0)*_trip(b,q,0)<0 and abs(_trip(a,p,0)-_trip(b,q,0))<np.pi]
_sets=[{'C':1.83},{'C':2.71}]; _res={s['C']:_go(s['C']) for s in _sets}
check(__file__, [('1','何倍か',lambda s:_res[s['C']][0]),('2','t_1［年］',lambda s:_res[s['C']][1]),('3','φ',lambda s:np.pi-_om(s['C'])*_res[s['C']][1]),
                 ('4','φ',_sig(_p4,2)),('5','C',_sig(_c5[0],3))], vals=_sets, tol=1e-7)
_tex=[('4 t1',_sig(_t4,2),.71,1e-9),('4 t_w',_sig(_w4[0],2),1.3,1e-9),('4 合計',_sig(2*_t4+_w4[0],2),2.7,1e-9),('5 C の式',_c5[0],2**(5/3)-1,1e-7)]
for _n,_p,_a,_e in _tex: assert abs(_p-_a)<=_e*abs(_a),(_n,_p,_a)
print('丸める前 t1, φ, t_w（0〜6年の全解）, 合計 =',_t4,_p4,_w4,2*_t4+_w4[0],' 与えられた値では',_tg,_pg,_wg,2*_tg+_wg)
print('t1=0.71 に丸めてから計算すると t_w =',(2-2*.71)/(1-1/1.874),'  (5) C（1.02〜3.6 の全解）=',_c5)
print('PHY-GRV-003：記述の値',len(_tex),'個と一致')

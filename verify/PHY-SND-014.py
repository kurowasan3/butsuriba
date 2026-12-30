# J084-1: moving bat, echoes from two stationary surfaces separated by d -> cancellation condition; wind case
import numpy as np
from scipy.optimize import brentq
V=340.; d=0.004; v=8.0
def te_of(t,s,vb,x0=-5.0):
    xb=lambda tt: x0+vb*tt
    g=lambda te: V*(t-te)-((s-xb(te))+(s-xb(t)))
    return brentq(g,-10,t)
for vb in (v,-v):
    t=0.2
    dt=te_of(t,0.0,vb)-te_of(t,d,vb)
    # destructive if f*dt = 1/2 -> f = 1/(2 dt)
    f=1/(2*dt); print('vb',vb,' f_min_cancel',f,' formula',(V-vb)/(4*d))
    # echo frequency heard by bat
    h=1e-6; fe=f*(te_of(t+h,0.0,vb)-te_of(t-h,0.0,vb))/(2*h); print('   heard',fe,' formula',(V+vb)/(4*d))
f1=(V-v)/(4*d); f2=(V+v)/(4*d)
print('inverse d',V/(2*(f1+f2)),' v',V*(f2-f1)/(f1+f2))
# wind w toward cliff, bat at rest: phase difference f*(d/(V+w)+d/(V-w))
w=10.
print('wind f_cancel',1/(2*(d/(V+w)+d/(V-w))),' formula',(V**2-w**2)/(4*d*V))
print('numbers: d=V/(2(f1+f2)) with f1=20.75k? ', 340/(2*(41.5e3+43.5e3)), 340*(43.5-41.5)/(85))

# 登録した答えとの照合（山が出た時刻と届く時刻を1つずつ追う。ドップラーの公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import fsolve, minimize_scalar
def _arr(te,s,V,vb,w,x0):                       # 時刻 te に出た山が面 s で反射してコウモリに届く時刻（崖の面が s=0、右が正、風 w は崖の向き）
    t1=te+(s-(x0+vb*te))/(V+w)                  # 面に着く時刻
    return brentq(lambda t: (V-w)*(t-t1)-(s-(x0+vb*t)),t1,t1+1e4*abs(x0)/V,xtol=1e-15,rtol=1e-15)
def _dt(V,d,vb=0.,w=0.):                        # 同じ時刻に届く2つの反射波の、出された時刻の差
    x0=-40*d; t=_arr(0.,0.,V,vb,w,x0)           # 崖の面で反射した山（te=0）が届く時刻
    return brentq(lambda te:_arr(te,-d,V,vb,w,x0)-t,0,40*d/V,xtol=1e-15*d/V,rtol=1e-15)
def _first(V,d,vb=0.,w=0.):                     # 振動数を0から上げ、2つの波の和の強さがはじめて極小になる所
    T=_dt(V,d,vb,w); I=lambda f: abs(1+np.exp(2j*np.pi*f*T))**2
    fs=np.linspace(0,3*V/d,3001); y=I(fs); k=next(k for k in range(1,3000) if y[k]<=y[k-1] and y[k]<y[k+1])
    r=minimize_scalar(I,bounds=(fs[k-1],fs[k+1]),method='bounded',options=dict(xatol=1e-12*V/d)); assert r.fun<1e-10
    return r.x
def _heard(f,V,d,vb): return 1/(_arr(1/f,0.,V,vb,0.,-40*d)-_arr(0.,0.,V,vb,0.,-40*d))   # 続く2つの山が届く間隔から
def _lam(f,V,vb): return V*9/f-(vb/f+V*(9/f-1/f))                                       # 同じ時刻の、続く2つの山の位置の差
_fA=lambda q:_first(q['V'],q['d']); _fB=lambda q:_first(q['V'],q['d'],q['v']); _fC=lambda q:_first(q['V'],q['d'],-q['v'])
_fBp=lambda q:_heard(_fB(q),q['V'],q['d'],q['v']); _f5=lambda q:_first(q['V'],q['d'],0.,q['w'])
_z=fsolve(lambda z:[_first(340.,z[0]*1e-3,z[1])/41.5e3-1,_first(340.,z[0]*1e-3,-z[1])/43.5e3-1],[1.7,5.],xtol=1e-10)   # (4) d[mm]、v を逆算
print('(4) 丸める前 d=%.7f mm, v=%.6f m/s'%tuple(_z))
_sets=[dict(V=2.9,v=.43,d=.71,w=.87,f=1.37),dict(V=1.7,v=.91,d=1.3,w=.29,f=.63)]
check(__file__, [('1','f_A',_fA),('2','波長',lambda q:_lam(q['f'],q['V'],q['v'])),('2','f_B',_fB),('2',"f_B'",_fBp),('3','f_C',_fC),
                 ('4','d',_z[0]*1e-3),('4','v',_z[1]),('5','振動数',_f5)], vals=_sets)
_tab=[]
for _q in _sets:                                # 記述欄：(3) f_C と f_B′ が等しい、(5) f_A との比（解説の 1−w²/V²）
    _tab+=[('3 f_C と f_B′',_fC(_q),_fBp(_q),1e-6),('5 f/f_A',_f5(_q)/_fA(_q),1-_q['w']**2/_q['V']**2,1e-6)]
    assert _f5(_q)<_fA(_q)                      # (5) f_A より小さい
for _k,_p,_a,_t in _tab: assert abs(_p-_a)<=_t*abs(_a), (_k,_p,_a)
print('PHY-SND-014：記述の式',len(_tab),'個と一致')

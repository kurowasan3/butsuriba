# N52-1 Millikan with polarity reversal: radius from difference, charge from sum
import numpy as np, sympy as sp
eta,rho,rho0,g,a,q,Ef,vu,vd=sp.symbols('eta rho rho0 g a q E v_u v_d',real=True)
W=sp.Rational(4,3)*sp.pi*a**3*(rho-rho0)*g
# polarity1: electric force up: q E - W = 6 pi eta a vu (vu up positive)
# polarity2: electric force down: q E + W = 6 pi eta a vd (vd down positive)
sol=sp.solve([sp.Eq(q*Ef-W,6*sp.pi*eta*a*vu),sp.Eq(q*Ef+W,6*sp.pi*eta*a*vd)],[q,rho],dict=True)[0]
print('q=',sp.simplify(sol[q]))
asol=sp.solve(sp.Eq(W,6*sp.pi*eta*a*(vd-vu)/2),a)
print('a=',asol)
# numeric data generation
etan,rhon,rho0n,gn,dn,Vn=1.82e-5,875.,1.20,9.80,6.00e-3,360.
an=9.0e-7; etrue=1.602e-19; En=Vn/dn
Wn=4/3*np.pi*an**3*(rhon-rho0n)*gn; k=6*np.pi*etan*an
data=[]
for n in [4,7,2,5]:
    qn=n*etrue
    vu_=(qn*En-Wn)/k; vd_=(qn*En+Wn)/k
    data.append((float('%.3g'%(vu_*1e5)),float('%.3g'%(vd_*1e5))))
print('data (1e-5 m/s, up-positive vu, down vd):',data)
# solve from rounded data
vus=np.array([d[0] for d in data])*1e-5; vds=np.array([d[1] for d in data])*1e-5
vg=(vds-vus)/2; print('vg each',vg)
vgm=vg.mean()
a_est=np.sqrt(9*etan*vgm/(2*(rhon-rho0n)*gn)); print('a est',a_est)
qs=6*np.pi*etan*a_est*(vus+vds)/(2*En); print('q',qs/1e-19)
diffs=np.diff(np.sort(qs)); print('sorted diffs',diffs/1e-19)
ns=np.round(qs/1.6e-19); print('n',ns)
print('e est',qs.sum()/ns.sum())
# alternative: each pair's own radius
a_i=np.sqrt(9*etan*vg/(2*(rhon-rho0n)*gn)); q_i=6*np.pi*etan*a_i*(vus+vds)/(2*En)
print('per-pair q',q_i/1e-19,' e',q_i.sum()/ns.sum())
# physical check: terminal-velocity relaxation time m/(6 pi eta a)
mn=4/3*np.pi*an**3*rhon; print('tau',mn/(6*np.pi*etan*an))
# solution-path numbers with averaged vg, and (4) balancing voltage for measurement 3
print('vg mean',vgm,' a',a_est,' coef',3*np.pi*etan*a_est/En)
v1,v2=vus[2],vds[2]; print("V' (4) =",Vn*(v2-v1)/(v1+v2))
# independent: true n=2 drop: W/(q/d)
print("V' true", Wn*dn/(2*etrue))

# 登録した答えとの照合（採点欄が無いので、答えの式・数値を表にして比べる）。運動方程式を数値積分して終端速度を作り、a、q に戻るかを見る
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, least_squares
_G=9.80
def _vt(a_,q_,E_,et,r,r0,g_):                  # 上向き正の終端速度。E_ は上向きを正とした静電気力 qE の E（極性①で正、②で負）
    m_=4/3*np.pi*a_**3*r; F=lambda v:q_*E_-4/3*np.pi*a_**3*(r-r0)*g_-6*np.pi*et*a_*v
    T=m_/(6*np.pi*et*a_); return solve_ivp(lambda t,y:[F(y[0])/m_],[0,40*T],[0],method='LSODA',rtol=1e-11,atol=1e-14).y[0,-1]
_r3=lambda z: float(f'{z:.2e}')                # 有効数字3桁に丸める
_ok=lambda a_,b_,t=1e-6: abs(float(a_)-float(b_))<=t*abs(float(b_))
_tex=[]
for a_,q_,V_,d_,et,r,r0,g_ in [(.83,9.7,2.3,.71,.37,1.9,.23,1.7),(1.21,3.1,1.4,.93,.52,1.3,.11,2.6)]:   # 2組目は v1<0（①でも下降）
    v1_=_vt(a_,q_,V_/d_,et,r,r0,g_); v2_=-_vt(a_,q_,-V_/d_,et,r,r0,g_)
    _tex+=[('1 a',a_,1.5*np.sqrt(et*(v2_-v1_)/((r-r0)*g_)),1e-6),('2 q',q_,3*np.pi*et*a_*d_*(v1_+v2_)/V_,1e-6)]
assert v1_<0<v2_
# (3) 測定値4組・8つのつり合いの式に、a（共通）と4つの電気量を最小二乗で当てはめる
_v1=np.array([3.98,13.3,-2.24,7.10]); _v2=np.array([20.9,30.3,14.7,24.0]); _E=360/6.00e-3
def _res(p):                                   # p=(a/µm, q/1e-19 C)。力の残差を抵抗力の係数で割り、速さ 1e-5 m/s の単位にする
    a_=p[0]*1e-6; k_=6*np.pi*1.82e-5*a_; w_=4/3*np.pi*a_**3*(875-1.20)*_G; f=p[1:]*1e-19*_E
    return np.r_[(f-w_)/k_*1e5-_v1,(f+w_)/k_*1e5-_v2]
_p=least_squares(_res,[1.3,5,5,5,5],xtol=1e-14,ftol=1e-14).x; _a,_q=_p[0]*1e-6,_p[1:]
assert abs(_res(_p)).max()<.05                 # 同じ油滴（a が共通）として合う
_es=np.linspace(.9,4,31001); _dev=np.array([abs(_q/x-np.round(_q/x)).max() for x in _es])
_e0=_es[_dev<.05].max(); _n=np.round(_q/_e0)   # すべてがほぼ整数倍になる最大の単位（.9〜4 を走査）
assert list(_n)==[4,7,2,5] and np.ptp(_es[_dev<.05])<.05     # 解はひとかたまり
_e=(_n@_q)/(_n@_n); _e2=_q.sum()/_n.sum()      # 最小二乗の傾きと、総和から
assert _r3(_e)==_r3(_e2)
_w=4/3*np.pi*_a**3*(875-1.20)*_G
_V=brentq(lambda U:_q[2]*1e-19*U/6.00e-3-_w,1,5000)          # (4) 測定3の電気量で力がつり合う電圧
assert _V>360                                  # 360 V では足りず下降（測定3と合う）
_tex+=[('3 a',_r3(_a),9.00e-7,1e-9),('3 e',_r3(_e*1e-19),1.60e-19,1e-9),('4 V',_r3(_V),4.89e2,1e-9)]
for _m,_c,_f,_t in _tex: assert _ok(_f,_c,_t),_m             # 名前、計算、答え、ずれの範囲
print('丸める前',_a,_e,_e2,_V); print('PHY-PHO-001：答えの式・数値',len(_tex),'個と一致')

# P08-1 throwing over a wall: envelope, minimum speed, landing interval, min speed to target
import sympy as sp, numpy as np
x,y,t,V,g,H,d,D=sp.symbols('x y t V g H d D',positive=True)
T=sp.symbols('T',real=True)
traj=x*T-g*x**2*(1+T**2)/(2*V**2)
Tst=sp.solve(sp.diff(traj,T),T)[0]; env=sp.simplify(traj.subs(T,Tst)); print('envelope',env)
# min V to clear wall top (d,H): H = V^2/2g - g d^2/2V^2
sol=sp.solve(sp.Eq(H,env.subs(x,d)),V**2) ; print('V^2 min candidates',sol)
Vs=sp.symbols('Vs',positive=True)
print(sp.solve(sp.Eq(H,(Vs/(2*g)-g*d**2/(2*Vs)).subs(x,d)),Vs))
# landing interval with V^2=3gd, H=d
tt=sp.solve(sp.Eq(traj.subs({x:d,V:sp.sqrt(3*g*d)}),d),T); print('tan bounds',tt)
R=lambda tv: sp.nsimplify(sp.simplify(2*3*g*d*tv/(g*(1+tv**2))))
print('R at bounds',[sp.radsimp(sp.simplify(R(tv))) for tv in tt])
# brute force numeric: scan angles
gg,dd=9.8,1.0; VV=np.sqrt(3*gg*dd)
ths=np.linspace(1e-4,np.pi/2-1e-4,400001); tn=np.tan(ths)
yw=dd*tn-gg*dd**2*(1+tn**2)/(2*VV**2); ok=yw>=dd
Rg=VV**2*np.sin(2*ths)/gg
print('numeric landing range',Rg[ok].min(),Rg[ok].max(), 'pred',2-np.sqrt(2)/2,2+np.sqrt(2)/2)
# min speed to land at D>d behind wall
def vmin_formula(Hh,dv,Dv,G=9.8):
    if dv*(1-dv/Dv)>=Hh: return np.sqrt(G*Dv)
    tv=Hh*Dv/(dv*(Dv-dv)); return np.sqrt(G*Dv*(1+tv**2)/(2*tv))
def vmin_numeric(Hh,dv,Dv,G=9.8):
    best=1e9
    for th in np.linspace(1e-4,np.pi/2-1e-4,200001)[::1]:
        pass
    th=np.linspace(1e-4,np.pi/2-1e-4,2000001); tn=np.tan(th)
    v2=G*Dv/np.sin(2*th)   # speed needed to land at D
    yw=dv*tn-G*dv**2*(1+tn**2)/(2*v2)
    ok=yw>=Hh; return np.sqrt(v2[ok].min())
for Hh,dv,Dv in [(1,2,10),(3,2,10),(1,1,4),(0.5,1,4)]:
    print(Hh,dv,Dv,vmin_formula(Hh,dv,Dv),vmin_numeric(Hh,dv,Dv))
# check symbolic formula for case 2: tan = H D/(d(D-d)); V^2 = g D (1+tan^2)/(2 tan)
tv=H*D/(d*(D-d)); print(sp.simplify(g*D*(1+tv**2)/(2*tv)))

# 登録した答えとの照合（位置を時刻で追い、角度を端まで走査する。包絡線・判別式・最大射程の公式は使わない）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.optimize import brentq, minimize_scalar
_TH=np.linspace(1e-3,np.pi/2-1e-3,3001)
_yat=lambda x_,th_,V_,g_: V_*np.sin(th_)*(x_/(V_*np.cos(th_)))-g_*(x_/(V_*np.cos(th_)))**2/2                 # x に着く時刻での高さ
def _ymax(x_,V_,g_):                            # 角度を走査した最高の高さと、その角
    i=int(np.argmax(_yat(x_,_TH,V_,g_))); r=minimize_scalar(lambda q:-_yat(x_,q,V_,g_),bounds=(_TH[max(i-1,0)],_TH[min(i+1,3000)]),method='bounded',options=dict(xatol=1e-11)); return -r.fun,r.x
_fall=lambda th_,V_,g_: V_*np.cos(th_)*(2*V_*np.sin(th_)/g_)                                              # 地面に戻る時刻での x
_V1=lambda g_,d_,H_: brentq(lambda V_:_ymax(d_,V_,g_)[0]-H_,.3*np.sqrt(g_*(d_+H_)),9*np.sqrt(g_*(d_+H_)),xtol=1e-13)
_sets=[dict(g=9.8,V=7.3,T=1.37,x=2.1,H=1.9,d=1.3),dict(g=3.1,V=4.9,T=.58,x=3.4,H=.47,d=2.6)]
check(__file__, [('1','y',lambda s:_yat(s['x'],np.arctan(s['T']),s['V'],s['g'])),('2','V_1',lambda s:_V1(s['g'],s['d'],s['H']))], vals=_sets)
_tex=[]
for s_ in _sets:                                # (1) 届く高さの上限。上限より下（地面より下も）の点には必ず角度があり、上には無い
    g_,V_,x_=s_['g'],s_['V'],s_['x']; ym,_=_ymax(x_,V_,g_); _tex.append(('1 届く高さの上限',ym,V_**2/(2*g_)-g_*x_**2/(2*V_**2),1e-6))
    y_=_yat(x_,_TH,V_,g_); assert y_.max()<=ym+1e-12
    for q in np.linspace(-3*ym,ym*(1-1e-4),30): assert np.any((y_[:-1]-q)*(y_[1:]-q)<=0)
# (3) V²=3gd, H=d。角度を走査し、壁を越えるものだけの落下点を見る
g_,d_=9.8,1.3; V_=np.sqrt(3*g_*d_); h_=_yat(d_,_TH,V_,g_)-d_; ok_=h_>=0; i_=np.flatnonzero(np.diff(ok_)); assert len(i_)==2                    # 越える角度の範囲は1つ
_lo,_hi=[brentq(lambda q:_yat(d_,q,V_,g_)-d_,_TH[i],_TH[i+1],xtol=1e-14) for i in i_]; X=_fall(_TH[ok_],V_,g_)/d_
assert _fall(_hi,V_,g_)/d_<=X.min() and X.max()<=_fall(_lo,V_,g_)/d_ and np.all(np.diff(X)<0) and X.min()>1    # 端は両方ともかすめる軌道で、間は抜けなく埋まる
_tex+=[('3 近い端/d',_fall(_hi,V_,g_)/d_,2-np.sqrt(2)/2,1e-6),('3 遠い端/d',_fall(_lo,V_,g_)/d_,2+np.sqrt(2)/2,1e-6),('3 近い端の tanθ',np.tan(_hi),3+np.sqrt(2),1e-6),
       ('3 遠い端の tanθ',np.tan(_lo),3-np.sqrt(2),1e-6),('3 45°の x=d での高さ/d（解説）',_yat(d_,np.pi/4,V_,g_)/d_,2/3,1e-6)]
# (4) 各角度で (D,0) に落ちる速さを求め、壁を越えるものの中で最小を探す
def _need(th_,D_,g_): c=np.sqrt(g_*D_); return brentq(lambda V_:_fall(th_,V_,g_)-D_,.1*c,99*c,xtol=1e-14*c,rtol=1e-14)
def _vmin(g_,H_,d_,D_):
    A=np.linspace(.01,np.pi/2-.01,500); W=np.array([_need(q,D_,g_) for q in A]); f=lambda q:_yat(d_,q,_need(q,D_,g_),g_)-H_; F=np.array([f(q) for q in A])
    i=int(np.argmin(W)); r=minimize_scalar(lambda q:_need(q,D_,g_),bounds=(A[i-1],A[i+1]),method='bounded',options=dict(xatol=1e-11))
    c=[r.fun]*int(f(r.x)>=0)+[_need(brentq(f,A[j],A[j+1],xtol=1e-14),D_,g_) for j in np.flatnonzero(np.diff(F>=0))]
    assert min(c)<=W[F>=0].min()+1e-12 and W[F>=0].min()/min(c)<1.01; return min(c),f(r.x)+H_        # 最小の速さと、壁が無いときの最良の角での x=d の高さ（場合分けの境目の H）
for g_,d_,D_,hs in [(9.8,1.3,4.1,(.3,.85,1.4,5.)),(3.1,2.6,3.3,(.2,.5,.9,3.))]:
    Hc=_vmin(g_,.1,d_,D_)[1]; _tex.append(('4 境目の H',Hc,d_*(D_-d_)/D_,1e-6)); assert hs[1]<Hc<hs[2]
    for H_ in hs: _tex.append((f'4 最小の速さ（H {"≦" if H_<=Hc else ">"} 境目）',_vmin(g_,H_,d_,D_)[0],np.sqrt(g_*D_) if H_<=Hc else np.sqrt(g_*(D_**2*H_**2+d_**2*(D_-d_)**2)/(2*H_*d_*(D_-d_))),1e-6))
for _n,_p,_q,_e in _tex: assert abs(_p-_q)<=_e*abs(_q),(_n,_p,_q)
print('PHY-KIN-003：記述の式・数値',len(_tex),'個と一致')

# PHY-OSC-056 検証：動ける台上の「円弧＋水平区間＋円弧」の往復運動
import sympy as sp, numpy as np
from scipy.integrate import quad, solve_ivp
m,M,g,R,l,phi=sp.symbols('m M g R ell phi',positive=True)
mu=m*M/(m+M)
# 水平区間での相対速さ（運動量0，エネルギー保存，微小角）
u=sp.sqrt(2*m*g*R*phi**2/2/mu)
w=sp.sqrt(m*g*R/(mu*R**2))          # E = 1/2 mu (R phidot)^2 + 1/2 m g R phi^2
print('u =',sp.simplify(u),' omega^2 =',sp.simplify(w**2))
T=2*sp.pi/w+2*l/u
print('T =',sp.simplify(T), ' check u=R w phi:',sp.simplify(u-R*w*phi))
# 逆問題
T1s,T2s,p1=sp.symbols('T1 T2 phi1',positive=True)
Tf=lambda ph: 2*sp.pi/w+2*l/(R*w*ph)
sol=sp.solve([sp.Eq(Tf(p1),T1s),sp.Eq(Tf(2*p1),T2s)],[M,l],dict=True)
print('inverse:',[ {k:sp.simplify(v) for k,v in s.items()} for s in sol])
print('expected ell:',sp.simplify(2*sp.pi*R*p1*(T1s-T2s)/(2*T2s-T1s)))
print('expected M/m:',sp.simplify(1/(4*sp.pi**2*R/(g*(2*T2s-T1s)**2)-1)))
# 数値：厳密な形状で周期を積分（非線形）して微小角公式と比較
mv,Mv,gv,Rv,lv=1.0,3.0,9.8,1.0,0.5
muv=mv*Mv/(mv+Mv)
def prof(xi):
    a=abs(xi)-lv/2
    if a<=0: return 0.0,0.0
    y=Rv-np.sqrt(Rv**2-a**2); yp=a/np.sqrt(Rv**2-a**2)*np.sign(xi); return y,yp
for ph0 in [0.02,0.05,0.1]:
    h0=Rv*(1-np.cos(ph0)); xmax=lv/2+Rv*np.sin(ph0)
    def f(xi):
        y,yp=prof(xi); return 1/np.sqrt(2*mv*gv*(h0-y)/(muv+mv*yp**2))
    # 端点の特異性は quad で処理
    Tnum=2*(quad(f,-xmax,-lv/2,limit=200)[0]+quad(f,-lv/2,lv/2)[0]+quad(f,lv/2,xmax,limit=200)[0])
    Tform=float(T.subs({m:mv,M:Mv,g:gv,R:Rv,l:lv,phi:ph0}))
    print(f'phi0={ph0}: Tnum={Tnum:.5f}  Tformula={Tform:.5f}  rel={abs(Tnum/Tform-1):.2e}')
# 台の移動範囲を運動方程式の数値積分で確認（ph0=0.05）
ph0=0.05; h0=Rv*(1-np.cos(ph0)); xmax=lv/2+Rv*np.sin(ph0)
def rhs(t,s):
    X,xi,V,vxi=s
    y,yp=prof(xi)
    a=abs(xi)-lv/2
    ypp=(Rv**2/(Rv**2-a**2)**1.5) if a>0 else 0.0
    # Lagrange: 運動量保存で X を消去した1自由度：(mu+m yp^2) xi'' + m yp ypp xi'^2 + m g yp = 0
    axi=-(mv*yp*ypp*vxi**2+mv*gv*yp)/(muv+mv*yp**2)
    return [V,vxi,-mv/(mv+Mv)*axi,axi]
s=solve_ivp(rhs,[0,30],[0,-xmax,0,0],max_step=1e-3,rtol=1e-9,atol=1e-12)
X=s.y[0]; print('platform range num =',X.max()-X.min(),' formula =',mv/(mv+Mv)*(lv+2*Rv*np.sin(ph0)))
print('max rel angle on right side =',np.arcsin((s.y[1].max()-lv/2)/Rv))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_l,_V,_q,_a=sp.symbols('l _V _q _a',positive=True); _Vs=sp.symbols('_Vs')
_Ve=sp.solve(sp.Eq(m*(_q+_Vs)+M*_Vs,0),_Vs)[0]               # 台の速度（全運動量 0，_q：台に対する Q の速度）
_Kq=sp.simplify(m*(_q+_Ve)**2/2+M*_Ve**2/2)
_E0=m*g*R*phi**2/2
_u=sp.solve(sp.Eq(_Kq,_E0),_q)[0]
_w=sp.sqrt(m*g*R/sp.simplify(2*_Kq.subs(_q,R*_a)/_a**2))     # E=(1/2)I φ'^2+(1/2)m g R φ^2
_ang=sp.solve(sp.Eq(m*g*R*_a**2/2,_Kq.subs(_q,_u)),_a)[0]    # DE 上の最高点
_T=2*sp.pi/_w+2*_l/_u; _wd=-_Ve/_q*(_l+2*R*phi)              # 台の変位＝台の速度/相対速度 × 相対変位
_inv=sp.solve([sp.Eq(_T.subs(phi,p1),T1s),sp.Eq(_T.subs(phi,2*p1),T2s)],[M,_l],dict=True); assert len(_inv)==1
_vals=[{m:1.3,M:2.9,g:9.8,R:.83,_l:.37,phi:.071,p1:.043}, {m:.6,M:.94,g:9.8,R:2.1,_l:1.6,phi:.033,p1:.052}]
for _s in _vals: _s['phi_0']=_s.pop(phi); _s[phi]=_s['phi_0']; _s[T1s],_s[T2s]=[float(_T.subs({**{z:c for z,c in _s.items() if z!='phi_0'},phi:_j*_s[p1]})) for _j in (1,2)]
check(__file__, [('1','u',_u), ('2','ω',_w), ('3','最高点の角',_ang), ('3','T',_T), ('4','幅',_wd), ('5','M',_inv[0][M]), ('5','l',_inv[0][_l])], vals=_vals)
_tb=sp.limit(2*_T.subs(phi,2*p1)-_T.subs(phi,p1),M,sp.oo)    # 2T2-T1 は M とともに増え，M→∞ の値より小さい
_tex=[('5 上限',_tb,2*sp.pi*sp.sqrt(R/g))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(_f.subs(_s),_c.subs(_s)) and 2*_s[T2s]-_s[T1s]<_f.subs(_s), _n
for _s in _vals:                         # 上限をこえると M は負
    _z={**_s,T2s:_s[T1s]/2+.515*float(_tb.subs(_s))}; assert _inv[0][M].subs(_z)<0<_inv[0][M].subs(_s)
_nv={m:mv,M:Mv,g:gv,R:Rv,_l:lv}          # 数値は円弧の形そのままなので，微小角の近似の分だけずれる
_numc=[('T',Tnum,_T.subs(_nv).subs(phi,.1),2e-3), ('幅',X.max()-X.min(),_wd.subs(_nv).subs(phi,ph0),1e-3), ('角',np.arcsin((s.y[1].max()-lv/2)/Rv),_ang.subs(_nv).subs(phi,ph0),1e-5)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）

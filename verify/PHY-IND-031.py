# K20262-1: superconducting square frame rotating about vertical edge in horizontal uniform B (along +y)
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
# --- independent simulation: Lorentz-force torque + circuit equation L di/dt = -dPhi_ext/dt
def sim(phi0,Om0,B=1.0,l=1.0,M=1.0,L=1.0,tmax=60,dense=True):
    def rhs(t,y):
        phi,om,i=y
        c,s=np.cos(phi),np.sin(phi)
        # loop path: axis-bottom -> far-bottom -> far-top -> axis-top ; area vector e_r x z = (s,-c,0)
        # far vertical side carries current +z ; force = i*l*(z x B y) = -i l B x
        F=np.array([-i*l*B,0.0,0.0]); rpos=np.array([l*c,l*s,0.0])
        tau=np.cross(rpos,F)[2]
        # horizontal sides: forces along z only (no z-torque); axis side: r=0
        # external flux through area vector (s,-c,0): Phi_ext = B*l^2*(-c);  dPhi/dt = B l^2 s om
        di=-(B*l*l*s*om)/L
        return [om,tau/(M*l*l),di]
    return solve_ivp(rhs,[0,tmax],[phi0,Om0,0.0],rtol=1e-10,atol=1e-12,dense_output=True,max_step=0.01)
B=l=M=L=1.0
# (1) i(phi) formula check
s=sim(np.pi/2,0.3)
ph,om,i=s.y; pred=B*l*l*(np.cos(ph)-np.cos(np.pi/2))/L
print('(1) max |i - Bl^2(cos phi - cos phi0)/L| =',np.max(np.abs(i-pred)))
E=0.5*M*l*l*om**2+0.5*L*i**2; print('    energy conservation spread:',E.max()-E.min())
# (3) small oscillation period at phi0=pi/2: T=2π sqrt(LM)/(B l)
def period(phi0,amp=1e-3):
    s=sim(phi0,amp,tmax=40)
    t=np.linspace(0,40,400001); ph=s.sol(t)[0]-phi0
    zc=t[1:][(ph[:-1]<0)&(ph[1:]>=0)]
    return np.mean(np.diff(zc))
print('(3) T num=',period(np.pi/2),' theory=',2*np.pi*np.sqrt(L*M)/(B*l))
# (4) general phi0
for p0 in (np.pi/3,np.pi/6):
    print('(4) phi0=%.3f T num='%p0,period(p0),' theory=',2*np.pi*np.sqrt(L*M)/(B*l*np.sin(p0)))
# (5) threshold Omega_c = B l / sqrt(LM) =1 ; check max angle and full rotation
for Om in (0.6,0.99,1.01):
    s=sim(np.pi/2,Om,tmax=60); psi=s.y[0]-np.pi/2
    print('(5) Om=',Om,' max psi=',psi.max(),' theory asin=',np.arcsin(Om) if Om<1 else 'rotates', ' |i|max=',np.abs(s.y[2]).max())
# symbolic: equation of motion near phi0=pi/2
phi,ps,Bs,ls,Ls,Ms,p0=sp.symbols('phi psi B l L M phi0',positive=True)
tau=Bs**2*ls**4*(sp.cos(phi)-sp.cos(p0))*sp.sin(phi)/Ls
k=-sp.diff(tau,phi).subs(phi,p0); print('stiffness at phi0:',sp.simplify(k),' -> omega^2=',sp.simplify(k/(Ms*ls**2)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_i,_Om=sp.symbols('i Omega',positive=True)
_nv=sp.Matrix([sp.cos(phi),sp.sin(phi),0]); _ez=sp.Matrix([0,0,1]); _By=sp.Matrix([0,Bs,0])
_Ph=ls**2*_By.dot(_nv.cross(_ez))                                           # a→d→c→b の向きに右ねじの面積ベクトル
_ic=sp.solve(sp.Eq(Ls*_i+_Ph,_Ph.subs(phi,p0)),_i)[0]                       # 抵抗 0 なので全磁束が変わらない（はじめ i=0）
_Nm=sp.simplify((ls*_nv).cross(_i*ls*_ez.cross(_By)).dot(_ez))              # 辺 dc の力 i l z×B のモーメント（上下の辺の力は z 方向、辺 ab は軸の上）
_T=2*sp.pi/sp.sqrt(sp.simplify(-sp.diff(_Nm.subs(_i,_ic),phi).subs(phi,p0)/(Ms*ls**2)))
_vals=[{Bs:.83,ls:.47,Ls:.61,Ms:.37,phi:.72,p0:1.13,_i:.9,_Om:.31}, {Bs:1.7,ls:.29,Ls:.23,Ms:1.9,phi:.41,p0:.58,_i:2.3,_Om:.44}]
check(__file__, [('1','i',_ic), ('2','力のモーメント',_Nm), ('3','T',_T.subs(p0,sp.pi/2)), ('4','T(φ_0)',_T)], vals=_vals)
# 運動エネルギー+Li^2/2 の保存：角 φ についての微分が 0
assert sp.simplify(_Nm.subs(_i,_ic)+sp.diff(Ls*_ic**2/2,phi))==0
# 記述の欄 (5)：φ0=π/2、ψ=φ−π/2
_U=sp.simplify((Ls*_ic**2/2).subs(p0,sp.pi/2).subs(phi,sp.pi/2+ps)); _K=Ms*ls**2*_Om**2/2
_Oc=sp.solve(sp.Eq(_K,_U.subs(ps,sp.pi/2)),_Om)[0]                          # 山（ψ=π/2）をちょうど越える角速度
_x=sp.Symbol('_x',positive=True); _sm=sp.solve(sp.Eq(_K,sp.expand_trig(_U).subs(sp.sin(ps),_x)),_x)[0]
_im=sp.solve(sp.Eq(_K,Ls*_i**2/2),_i)[0]
_desc=[('Ω の境界',Bs*ls/sp.sqrt(Ls*Ms),_Oc), ('sin ψ_max',_Om*sp.sqrt(Ls*Ms)/(Bs*ls),_sm), ('電流の最大値',_Om*sp.sqrt(Ms/Ls)*ls,_im)]
for _nm,_ans,_got in _desc:
    for _s in _vals: assert _ok(sp.N(sp.sympify(_ans).subs(_s)),sp.N(sp.sympify(_got).subs(_s))), _nm
# 数値積分（ローレンツ力と回路の式、すべて 1）と比べる
_n={Bs:B,ls:l,Ls:L,Ms:M}
assert np.max(np.abs(i-pred))<1e-9 and E.max()-E.min()<1e-9
for _p in (np.pi/2,np.pi/3,np.pi/6): assert _ok(period(_p),sp.N(_T.subs(_n).subs(p0,_p)),1e-4)
for _o in (.6,.99):
    s=sim(np.pi/2,_o); assert _ok((s.y[0]-np.pi/2).max(),np.arcsin(float(_sm.subs(_n).subs(_Om,_o))),1e-5) and _ok(np.abs(s.y[2]).max(),_im.subs(_n).subs(_Om,_o),1e-5)
s=sim(np.pi/2,1.01); assert _ok(_Oc.subs(_n),1) and s.y[1].min()>0              # 境界より速いと同じ向きに回り続ける

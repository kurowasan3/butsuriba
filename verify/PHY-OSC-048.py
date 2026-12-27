# S0103-1: bead A on vertical smooth hoop, string from A through small ring at top Q, weight B hanging
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
m,M,g,R,phi = sp.symbols('m M g R phi', positive=True)
# heights (up +), origin at center O. A at angle phi from lowest point
yA = -R*sp.cos(phi)
L_AQ = 2*R*sp.cos(phi/2)          # chord A-Q
yB = L_AQ                          # B rises by the same amount as chord grows (+const)
U = m*g*yA + M*g*yB
dU = sp.simplify(sp.diff(U,phi)); print('dU/dphi =', dU)
print('equilibria (non-zero):', sp.solve(sp.Eq(sp.cos(phi/2), M/(2*m)), phi))
# force method: tangential string component = M g cos(angle between chord and tangent)
# angle between chord AQ and tangent = half of arc AQ = (pi-phi)/2
Ft = M*g*sp.cos((sp.pi-phi)/2) - m*g*sp.sin(phi)
print('force method equals -dU/(R dphi):', sp.simplify(Ft + dU/R))
d2 = sp.diff(U,phi,2)
print('U\'\'(0) =', sp.simplify(d2.subs(phi,0)))
c = sp.symbols('c', positive=True)
phis = 2*sp.acos(M/(2*m))
print('U\'\'(phi*) =', sp.simplify(d2.subs(phi,phis)))
# small oscillation: KE = 1/2 m R^2 phid^2 + 1/2 M (dyB/dphi)^2 phid^2, dyB/dphi = -R sin(phi/2) ->0
omega2 = sp.simplify(d2.subs(phi,0)/(m*R**2)); print('omega^2 =', omega2, ' period =', sp.simplify(2*sp.pi/sp.sqrt(omega2)))
# energy drop from phi* to 0
dE = sp.simplify(U.subs(phi,phis) - U.subs(phi,0)); print('U(phi*)-U(0)=', sp.factor(sp.simplify(dE)))
v0 = sp.sqrt(2*dE/m); print('vA at bottom =', sp.simplify(v0))
# numeric: full equations of motion (Lagrangian), tension check
mv,Mv,gv,Rv = 1.0,1.2,9.8,0.5
def eom(t,y):
    p,pd = y
    yBp = -Rv*np.sin(p/2); yBpp = -Rv/2*np.cos(p/2)
    I = mv*Rv**2 + Mv*yBp**2
    dUdp = mv*gv*Rv*np.sin(p) + Mv*gv*yBp
    pdd = (-dUdp - Mv*yBp*yBpp*pd**2)/I
    return [pd, pdd]
ps = 2*np.arccos(Mv/(2*mv))
sol = solve_ivp(eom,[0,20],[ps-1e-7,0],rtol=1e-11,atol=1e-12,dense_output=True,max_step=1e-3)
p = sol.y[0]; pd = sol.y[1]
i = np.where(np.diff(np.sign(p))!=0)[0][0]
print('numeric speed at bottom:', abs(Rv*pd[i]), ' formula:', (2-Mv/mv)*np.sqrt(gv*Rv))
# tension T = M (g + yB'') with yB'' = yBp*pdd + yBpp*pd^2
T=[]
for k in range(0,i+1,50):
    pp,pdd_=p[k],pd[k]
    acc = eom(0,[pp,pdd_])[1]
    yBpp_t = -Rv*np.sin(pp/2)*acc - Rv/2*np.cos(pp/2)*pdd_**2
    T.append(Mv*(gv+yBpp_t))
print('min tension along path to bottom:', min(T), ' (positive => string taut)')
# whole motion: oscillates between +-phi* ? check minimum p
print('phi range in first 20 s:', p.min(), p.max(), ' phi*=',ps)
# small oscillation period numeric
sol2 = solve_ivp(eom,[0,20],[0.01,0],rtol=1e-11,atol=1e-13,max_step=1e-3)
zc = sol2.t[np.where(np.diff(np.sign(sol2.y[0]))!=0)[0]]
print('numeric period:', 2*np.mean(np.diff(zc)), ' formula:', 2*np.pi*np.sqrt(2*mv*Rv/((2*mv-Mv)*gv)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_vals=[{m:1.3,M:1.7,g:9.8,R:.41,phi:.8}, {m:.7,M:.93,g:9.8,R:1.6,phi:1.5}]
_c,_ph,_mu=sp.symbols('_c _ph _mu',positive=True)
_dc=sp.expand(sp.expand_trig(dU.subs(phi,2*_ph))/sp.sin(_ph)).subs(sp.cos(_ph),_c)      # dU/dφ=sin(φ/2)×(…)
_cs=sp.solve(sp.simplify(_dc),_c)[0]
_d0=d2.subs(phi,0); _T=2*sp.pi/sp.sqrt(_d0/(m*R**2))          # P の近くでは B の速さは2次の小ささ
_yB=sp.Function('_f'); _s1=sp.symbols('_s1'); _tt=sp.symbols('_tt')
_acc=sp.diff(L_AQ.subs(phi,_yB(_tt)),_tt,2).subs(sp.diff(_yB(_tt),_tt,2),0).subs(sp.diff(_yB(_tt),_tt),_s1).subs(_yB(_tt),0)     # P での B の加速度（φ''の係数 sin(φ/2) は 0）
_S=M*(g+_acc.subs(_s1,v0/R))
check(__file__, [('1','φ=0以外の位置の cos(φ/2)',_cs), ('3','周期',_T), ('4','v_P',v0), ('5','S',_S)], vals=_vals)
for _s in _vals:                         # つり合いと安定・不安定
    assert abs(dU.subs(phi,0).subs(_s))<1e-12 and abs(dU.subs(phi,phis).subs(_s))<1e-9 and _d0.subs(_s)>0>d2.subs(phi,phis).subs(_s)
_bd=[float(_z) for _z in sp.solve(sp.simplify(_S.subs(M,_mu*m)/(m*g*_mu)),_mu) if _z<2]
_tex=[('5 境目',_bd[0],2-sp.sqrt(2))]; assert len(_bd)==1
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
_Sr=lambda z: float(_S.subs({m:1,M:z,g:9.8,R:1})); assert _Sr(.97*_bd[0])<0<_Sr(1.03*_bd[0]) and _Sr(1.99)>0
_nv={m:mv,M:Mv,g:gv,R:Rv}; _ib=np.argmin(abs(p[:i+2]))
_numc=[('v',abs(Rv*pd[_ib]),v0.subs(_nv),1e-4), ('S',Mv*(gv-Rv/2*np.cos(p[_ib]/2)*pd[_ib]**2-Rv*np.sin(p[_ib]/2)*eom(0,[p[_ib],pd[_ib]])[1]),_S.subs(_nv),1e-3),
       ('周期',2*np.mean(np.diff(zc)),_T.subs(_nv),1e-4), ('φ*',ps,2*sp.acos(_cs).subs(_nv),1e-9)]
for _n,_c,_f,_tol in _numc: assert _ok(_c,_f,_tol), _n      # 数値積分（名前、数値、式の値、許す相対誤差）

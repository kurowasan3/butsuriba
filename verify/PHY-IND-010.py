# N45-2: rod enters field strip 0<=x<=w, rails closed by coil L, R=0
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
M,L,B,d,w,v0,x=sp.symbols('M L B d w v0 x',positive=True)
om=B*d/sp.sqrt(M*L)
# energy: 1/2 M v^2 + 1/2 L I^2 = 1/2 M v0^2 with I = B d x/L
I=B*d*x/L
v2=v0**2-L*I**2/M
print('v^2(x) =',sp.simplify(v2),' (om^2 x^2 form:',sp.simplify(v2-(v0**2-om**2*x**2)),')')
vth=sp.solve(sp.Eq(v2.subs(x,w),0),v0); print('threshold',vth)
v1=sp.sqrt(v2.subs(x,w)); print('v1',v1)
tin=sp.asin(om*w/v0)/om; print('time in field',tin)
# numeric
p=dict(M=0.3,L=0.05,B=0.6,d=0.4,w=0.5)
omn=p['B']*p['d']/np.sqrt(p['M']*p['L'])
def run(v0n,wall=None,T=20):
    # state x, v, I ; field strip [0,w]
    def f(t,y):
        X,V,Ii=y; inside=1.0 if 0<=X<=p['w'] else 0.0
        return [V,-inside*p['B']*p['d']*Ii/p['M'],inside*p['B']*p['d']*V/p['L']]
    evs=[]
    def exitw(t,y): return y[0]-p['w']
    def exit0(t,y): return y[0]+1e-9
    exit0.terminal=True; exit0.direction=-1
    s=solve_ivp(f,[0,T],[1e-12,v0n,0],events=[exitw,exit0],rtol=1e-11,atol=1e-13,max_step=1e-3)
    return s
vthn=p['B']*p['d']*p['w']/np.sqrt(p['M']*p['L']); print('vth num',vthn)
# pass-through case
v0n=1.5*vthn
s=run(v0n,T=3)
te=s.t_events[0][0]; ye=s.y_events[0][0]
print('exit time',te,'formula',np.arcsin(omn*p['w']/v0n)/omn)
print('exit v',ye[1],'formula',np.sqrt(v0n**2-omn**2*p['w']**2))
print('exit I',ye[2],'formula',p['B']*p['d']*p['w']/p['L'])
# rebound: start at x=w with -v1 and I=I1, run until x=0
def f2(t,y):
    X,V,Ii=y; inside=1.0 if 0<=X<=p['w'] else 0.0
    return [V,-inside*p['B']*p['d']*Ii/p['M'],inside*p['B']*p['d']*V/p['L']]
def at0(t,y): return y[0]
at0.terminal=True
s2=solve_ivp(f2,[0,5],[p['w']-1e-12,-ye[1],ye[2]],events=at0,rtol=1e-11,atol=1e-13,max_step=1e-3)
print('return to x=0: v',s2.y_events[0][0][1],'I',s2.y_events[0][0][2],' expect',-v0n,0)
# reflect case
v0n=0.6*vthn; s=run(v0n,T=5)
print('reflect: back at x=0 t',s.t_events[1][0],'formula pi/om',np.pi/omn,'v',s.y_events[1][0][1],'I',s.y_events[1][0][2])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
_s=sp.symbols('s',positive=True)
# コイルの式 L dI/dt = B d v → dI/dx = Bd/L、運動方程式 M v dv/dx = -B d I を x で積分する
_go=lambda x0,x1,i,V2: (lambda f: (f.subs(_s,x1),V2-2/M*sp.integrate(B*d*f,(_s,x0,x1))))(i+B*d/L*(_s-x0))
_I,_V2=_go(0,x,sp.S(0),v0**2); _I1,_V21=_go(0,w,sp.S(0),v0**2)
_I4,_V24=_go(w,0,_I1,_V21)                                # 壁ではね返り、同じ電流のまま x=w から x=0 へ
_om=sp.sqrt(sp.simplify(B*d*_I/(M*x)))                    # M x'' = -(定数) x の角振動数
_vals=[{M:.31,L:.052,B:.63,d:.44,w:.52,v0:1.63,x:.23}, {M:1.7,L:.84,B:1.9,d:.37,w:.81,v0:.92,x:.66}]
check(__file__, [('1','I',_I), ('1','v',sp.sqrt(_V2)), ('3','v_1',sp.sqrt(_V21)), ('3','I_1',_I1), ('4','速さ',sp.sqrt(sp.simplify(_V24))), ('4','電流の大きさ',sp.simplify(_I4)),
                 ('5','時間',sp.pi/_om)], vals=_vals)
# (2)(3) の文中の式
from scipy.integrate import quad as _quad
for _n in _vals:
    _M,_L,_B,_d,_w,_v=[_n[q] for q in (M,L,B,d,w,v0)]
    assert _ok(sp.solve(sp.Eq(_V21,0),v0)[0].subs(_n),_B*_d*_w/np.sqrt(_M*_L)) and _v>_B*_d*_w/np.sqrt(_M*_L)
    _g=sp.lambdify(x,1/sp.sqrt(_V2.subs({q:c for q,c in _n.items() if q!=x})))
    assert _ok(_quad(_g,0,_w)[0],np.sqrt(_M*_L)/(_B*_d)*np.arcsin(_B*_d*_w/(_v*np.sqrt(_M*_L))))      # t_1 = ∫dx/v
# 数値積分（v0 は通り抜ける境目の 1.5 倍と 0.6 倍）
_p={M:p['M'],L:p['L'],B:p['B'],d:p['d'],w:p['w'],v0:1.5*vthn}
assert _ok(te,tin.subs(_p)) and _ok(ye[1],sp.sqrt(_V21.subs(_p))) and _ok(ye[2],_I1.subs(_p))
assert _ok(-s2.y_events[0][0][1],_p[v0]) and _ok(s2.y_events[0][0][2],0)
assert len(s.t_events[0])==0 and _ok(s.t_events[1][0],(sp.pi/_om).subs(_p)) and _ok(-s.y_events[1][0][1],v0n)

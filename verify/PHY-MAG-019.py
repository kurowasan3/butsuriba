# O20072-1 : 鉛直磁場中の斜面上の荷電小物体（ドリフトと面から離れる点）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
q,m,B,g,th,u,t=sp.symbols('q m B g theta u t',positive=True)
vx,vy=sp.symbols('v_x v_y')
# 斜面座標: x 水平, y 斜面上向き, z 法線. 鉛直上向き = (0, sin, cos)
up=sp.Matrix([0,sp.sin(th),sp.cos(th)]); Bv=-B*up
v=sp.Matrix([vx,vy,0]); FL=q*v.cross(Bv)
print('Lorentz=',sp.simplify(FL.T))
N=sp.simplify(m*g*sp.cos(th)-FL[2]); print('N=',N)
ax=FL[0]/m; ay=(FL[1]-m*g*sp.sin(th))/m
vd=sp.solve(ay.subs(vy,0),vx)[0]; print('drift vd=',sp.simplify(vd))
w=sp.symbols('w'); om=q*B*sp.cos(th)/m
VX=vd+w*sp.cos(om*t); VY=w*sp.sin(om*t)
print('check eqs:',sp.simplify(sp.diff(VX,t)-ax.subs({vx:VX,vy:VY})),sp.simplify(sp.diff(VY,t)-ay.subs({vx:VX,vy:VY})))
cc=sp.solve(N.subs(vx,-sp.Symbol('C')),sp.Symbol('C'))[0]; print('c=',sp.simplify(cc))
umax=sp.simplify(2*vd+cc); print('u_max=',umax, '=', sp.simplify(umax - m*g/(q*B)*(2*sp.tan(th)+1/sp.tan(th))))
# 離れる点
wv=u-vd; cosT=(-cc-vd)/wv
Y=sp.simplify(wv/om*(1-cosT)); print('Y_leave=',Y,' check (u+c)/om:',sp.simplify(Y-(u+cc)/om))
v2=sp.simplify(cc**2+wv**2-(cc+vd)**2); E=sp.simplify(u**2-2*g*sp.sin(th)*Y)
print('speed^2 kin =',sp.factor(v2),' energy =',sp.factor(E),' diff',sp.simplify(v2-E))
# 数値: 運動方程式を積分し N=0 の点を探す
qv,mv,Bv_,gv,thv=1.0,1.0,1.0,9.8,np.pi/6
vdn=float(vd.subs({q:qv,m:mv,B:Bv_,g:gv,th:thv})); cn=float(cc.subs({q:qv,m:mv,B:Bv_,g:gv,th:thv}))
for uv in [2*vdn+cn-1, 2*vdn+cn+3]:
    def f(tt,y):
        X,Yy,VX_,VY_=y
        return [VX_,VY_,-qv*Bv_*np.cos(thv)/mv*VY_, qv*Bv_*np.cos(thv)/mv*VX_-gv*np.sin(thv)]
    def ev(tt,y): return mv*gv*np.cos(thv)+qv*Bv_*np.sin(thv)*y[2]
    ev.terminal=True; ev.direction=-1
    s=solve_ivp(f,(0,20),[0,0,uv,0],events=ev,rtol=1e-11,atol=1e-12)
    if s.t_events[0].size:
        yl=s.y_events[0][0]; om_=qv*Bv_*np.cos(thv)/mv
        print('u=',uv,' leaves at y=',yl[1],' theory',(uv+cn)/om_,' speed',np.hypot(yl[2],yl[3]),' theory',np.sqrt(uv**2-2*gv*np.sin(thv)*(uv+cn)/om_))
    else: print('u=',uv,' never leaves (theory: u<=umax)', uv<=2*vdn+cn, ' max y',max(s.y[1]),' theory 2w/om',2*(uv-vdn)/(qv*Bv_*np.cos(thv)/mv))

# 登録した答えとの照合（採点欄が無いので、答えの tex の式を表にして比べる）
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vgn=lambda s: s[m]*s[g]/(s[q]*s[B])
_lim=lambda s: _vgn(s)*(2*np.tan(s[th])+1/np.tan(s[th]))
_vals=[{q:1.3,m:.7,B:2.1,g:9.8,th:.6,vx:1.7,vy:-.9,t:.37}, {q:.8,m:1.9,B:1.4,g:9.8,th:1.1,vx:-2.3,vy:1.6,t:.83}]
for _s,_c in zip(_vals,(1.35,1.8)): _s[u]=_c*_lim(_s)             # (4) の条件を満たさない u（(3) の式は離れないとしたもの）
def _run(s,u0,tmax,ev=None):              # 斜面内の運動方程式（力は外積の成分）を数値積分
    _a=sp.lambdify((vx,vy),[sp.sympify(e).subs({k:s[k] for k in (q,m,B,g,th)}) for e in (ax,ay)])
    return solve_ivp(lambda tt,y:[y[2],y[3],*_a(y[2],y[3])],(0,tmax),[0,0,u0,0],events=ev,rtol=1e-11,atol=1e-12,dense_output=True)
_omn=lambda s: s[q]*s[B]*np.cos(s[th])/s[m]
_Nf=lambda s: sp.lambdify(vx,N.subs({k:s[k] for k in (q,m,B,g,th)}))
def _minN(s,u0):                          # 1周期の間の N の最小値（斜面から離れないとして）
    _T=2*np.pi/_omn(s); return _Nf(s)(_run(s,u0,_T).sol(np.linspace(0,_T,401))[2]).min()
_num=[]
for _s in _vals:
    _T=2*np.pi/_omn(_s); _r=_run(_s,_s[u],_T); _yt=_r.sol(_s[t]); _n=_Nf(_s)
    _e=lambda tt,y: _n(y[2])
    _e.terminal=True; _e.direction=-1
    _yl=_run(_s,_s[u],_T,_e).y_events[0][0]
    _vd=brentq(lambda V:float(ay.subs({**_s,vx:V,vy:0})),0,1e3)
    _num.append(dict(N=N.subs(_s),ax=ax.subs(_s),ay=ay.subs(_s),vd=_vd,vxt=_yt[2],vyt=_yt[3],ym=_r.sol(np.linspace(0,_T,4001))[1].max(),
                     lim=brentq(lambda U:_minN(_s,U),_vd,10*_lim(_s),rtol=1e-12),yl=_yl[1],vl=np.hypot(_yl[2],_yl[3])))
    # 離れた後：垂直抗力なしの3次元の運動で、本当に z>0 になる
    _P={k:_s[k] for k in (q,m,B,g,th)}; _u=np.array(up.subs(_P).tolist(),float)[:,0]
    _f3=lambda tt,y:[*y[3:],*(_s[q]/_s[m]*np.cross(y[3:],-_s[B]*_u)-_s[g]*_u)]
    _z=solve_ivp(_f3,(0,.3/_omn(_s)),[0,0,0,_yl[2],_yl[3],0],rtol=1e-11,atol=1e-14,dense_output=True).sol(np.linspace(.03,.3,50)/_omn(_s))[2]
    assert np.all(_z>0) and _yl[3]>0
_vg,_om=sp.symbols('v_g omega',positive=True)
_tex=[('1 N','N',m*g*sp.cos(th)+q*B*vx*sp.sin(th)), ('1 ax','ax',-_om*vy), ('1 ay','ay',_om*vx-g*sp.sin(th)), ('2 vd','vd',_vg*sp.tan(th)),
      ('3 vx','vxt',_vg*sp.tan(th)+(u-_vg*sp.tan(th))*sp.cos(_om*t)), ('3 vy','vyt',(u-_vg*sp.tan(th))*sp.sin(_om*t)), ('3 ymax','ym',2*(u-_vg*sp.tan(th))/_om),
      ('4 u の上限','lim',_vg*(2*sp.tan(th)+1/sp.tan(th))), ('5 y','yl',(u+_vg/sp.tan(th))/_om), ('5 速さ','vl',sp.sqrt(u**2-2*_vg*u*sp.tan(th)-2*_vg**2))]
for _n,_c,_f in _tex:                     # 名前、計算、答え
    for _s,_q in zip(_vals,_num): assert _ok(sp.sympify(_f).subs({_vg:_vgn(_s),_om:_omn(_s)}).subs(_s),_q[_c]), _n
for _th in (.15,.6154797,1.0,1.4):        # (4) の条件の抜けを u の走査で探す（u<v_d も含む）
    _s={**_vals[0],th:_th}
    for _c in (.02,.1,.3,.6,.9,.999,1.001,1.1,2,4): assert (_minN(_s,_c*_lim(_s))>=0)==(_c<=1), (_th,_c)
print('PHY-MAG-019：答えの式',len(_tex),'個と一致')

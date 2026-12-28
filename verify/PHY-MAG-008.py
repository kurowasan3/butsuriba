import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
m,q,B,E,l,v=sp.symbols('m q B E l v',positive=True)
v0=sp.sqrt(2*q*E*l/m); vp=sp.sqrt(v**2-v0**2)
vc=sp.solve(sp.Eq(v,2*vp),v); print('v_c:',vc)
vcs=vc[0]
Tc=sp.pi*m/(q*B)+2*sp.pi*m/(q*B)+2*m*(vcs-vcs/2)/(q*E)
print('T at v_c:',sp.simplify(Tc), ' alt l-form:',sp.simplify(Tc-(3*sp.pi*m/(q*B)+4*l/(vcs+vcs/2))))
dxB=2*m/(q*B)*(v-2*vp); TB=3*sp.pi*m/(q*B)+2*m*(v-vp)/(q*E)
dxA=2*m*v/(q*B); TA=sp.pi*m/(q*B)+2*m*v/(q*E)
print('vbar_A(v0-):',sp.simplify((dxA/TA).subs(v,v0)),'  vbar_B(v0+):',sp.simplify((dxB/TB).subs(v,v0)))
# numeric
M,Q,BB,EE,LL=1.0,1.0,1.0,1.0,1.0
def f(t,s):
    x,y,vx,vy=s
    if y>0: Bz=BB; Ey=0
    elif y<-LL: Bz=BB/2; Ey=0
    else: Bz=0; Ey=EE
    return [vx,vy,Q*vy*Bz/M,(Q*Ey-Q*vx*Bz)/M]
def cross(t,s): return s[1]
cross.direction=1
def sim(vv,ncyc=3):
    tend=ncyc*(3*np.pi+10*vv+10)
    s=solve_ivp(f,[0,tend],[0,0,0,vv],events=cross,rtol=1e-10,atol=1e-12,max_step=2e-3)
    te=[t for t in s.t_events[0] if t>1e-3]; xe=[y[0] for y,t in zip(s.y_events[0],s.t_events[0]) if t>1e-3]
    return te,xe
num=lambda ex,vv: float(ex.subs({m:M,q:Q,B:BB,E:EE,l:LL,v:vv}))
for vv in [1.0,1.5,float(vcs.subs({m:M,q:Q,E:EE,l:LL})),2.5]:
    te,xe=sim(vv)
    v0n=np.sqrt(2)
    if vv<v0n: dx,T=num(dxA,vv),num(TA,vv)
    else: dx,T=num(dxB,vv),num(TB,vv)
    print(f'v={vv:.4f}: num dx={xe[0]:.6f} T={te[0]:.6f} | formula dx={dx:.6f} T={T:.6f}; 2nd cycle dx={xe[1]-xe[0]:.6f}')

# 登録した答えとの照合（採点欄が無いので、答えの式を表にして比べる）。計算の側は、領域の境目で区切った運動方程式の数値積分だけを使う
from scipy.optimize import brentq
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
def _run(s,vv,n=1):                      # n 回目に y=0 を +y 向きに通過するまで。(x, 時刻, 下の磁場に入ったか)
    k,b,e,L=s[q]/s[m],s[B],s[E],s[l]; u=np.array([0,0,0,vv],float); t0=0; low=False; reg='上'; c=0
    while c<n:
        Bz,Ey={'上':(b,0),'層':(0,e),'下':(b/2,0)}[reg]
        g=lambda t,u: [u[2],u[3],*(k*(np.array([0,Ey,0])+np.cross([u[2],u[3],0],[0,0,Bz])))[:2]]
        top=lambda t,u: u[1]
        bot=lambda t,u: u[1]+L
        top.terminal=bot.terminal=True; top.direction=-1 if reg=='上' else 1; bot.direction=1 if reg=='下' else -1
        ev={'上':[top],'層':[top,bot],'下':[bot]}[reg]; end=1e3/(k*b)+10*vv/(k*e)
        if reg=='層' and u[3]<0:         # 下向きのあいだは速さ 0 になる時刻で区切る（わずかに −l を越えて戻る場合を見落とさない）
            turn=lambda t,u: u[3]
            turn.terminal=True; S=solve_ivp(g,[0,end],u,events=turn,rtol=1e-10,atol=1e-13)
            if S.y[1,-1]>-L: u=S.y[:,-1].copy(); u[3]=0; t0+=S.t[-1]; ev=[top]
            else: end=S.t[-1]
        S=solve_ivp(g,[0,end],u,events=ev,rtol=1e-9,atol=1e-12,max_step=.5/(k*b))
        u=S.y[:,-1].copy(); t0+=S.t[-1]; hit=0 if len(S.t_events[0]) else 1
        if reg=='上': u[1]=0; reg='層'
        elif reg=='下': u[1]=-L; reg='層'
        elif hit==0: u[1]=0; reg='上'; c+=1
        else: u[1]=-L; reg='下'; low=True
    assert abs(u[2])<1e-6*vv and _ok(u[3],vv,1e-6)            # 同じ向き・同じ速さで戻る
    return u[0],t0,low
_vals=[{m:1.3,q:.7,B:1.9,E:.8,l:.6}, {m:.45,q:1.6,B:.7,E:1.3,l:1.1}]
_rows=[]
for _s in _vals:
    _in=lambda u: _run(_s,u)[2]
    _lo,_hi=.05,20.
    assert not _in(_lo) and _in(_hi)
    while _hi-_lo>1e-7*_hi: _mid=(_lo+_hi)/2; _lo,_hi=(_lo,_mid) if _in(_mid) else (_mid,_hi)
    _v0=(_lo+_hi)/2                      # (1) 下の磁場に入る境の速さ
    assert all(_in(k*_v0)==(k>1) for k in (.2,.7,.99,1.01,1.5,5))
    _vc=brentq(lambda u: _run(_s,u)[0],1.02*_v0,3*_v0,xtol=1e-11)
    _us=np.r_[np.linspace(.1,.99,5),np.linspace(1.01,6,14)]*_v0; _x=np.array([_run(_s,u)[0] for u in _us])
    assert np.all((_x<0)==(_us>_vc)) and np.sum(np.diff(np.sign(_x))!=0)==1      # (3)(4) 閉じるのは v_c だけ。負になるのは v>v_c だけ
    _vA,_vB=.63*_v0,1.41*_v0; _A,_Bb,_C=_run(_s,_vA),_run(_s,_vB),_run(_s,_vc)
    _x2,_t2,_=_run(_s,_vB,3); assert _ok(_x2,3*_Bb[0]) and _ok(_t2,3*_Bb[1])     # 同じ運動のくり返し
    _um,_up=[(lambda R: R[0]/R[1])(_run(_s,(1+k)*_v0)) for k in (-1e-6,1e-6)]
    _rows.append((_s,_vA,_vB,{'v0':_v0,'X':_Bb[0],'vc':_vc,'T':_C[1],'uA':_A[0]/_A[1],'uB':_Bb[0]/_Bb[1],'u-':_um,'u+':_up}))
_V0=sp.sqrt(2*q*E*l/m); _vp=sp.sqrt(v**2-_V0**2); _Vc=2/sp.sqrt(3)*_V0
_tex=[('1 v_0','v0',_V0), ('2 X','X',2*m/(q*B)*(v-2*_vp)), ('3 v_c','vc',_Vc), ('3 v_c（l の式）','vc',sp.sqrt(8*q*E*l/(3*m))), ('3 周期','T',3*sp.pi*m/(q*B)+m*_Vc/(q*E)),
      ('4 u（v<v_0）','uA',2*v/(sp.pi+2*v*B/E)), ('4 u（v>v_0）','uB',2*(v-2*_vp)/(3*sp.pi+2*(v-_vp)*B/E)),
      ('4 v_0−0','u-',2*_V0/(sp.pi+2*_V0*B/E)), ('4 v_0+0','u+',2*_V0/(3*sp.pi+2*_V0*B/E))]
for _n,_c,_f in _tex:                    # 名前、計算、答え
    for _s,_vA,_vB,_g in _rows: assert _ok(_f.subs({**_s,v:_vA if _c=='uA' else _vB}),_g[_c],5e-3 if _c=='u+' else 3e-6), _n      # u+ は v' が (v−v_0)^(1/2) で 0 に近づく分だけずれる
print('PHY-MAG-008：答えの式',len(_tex),'個と一致')

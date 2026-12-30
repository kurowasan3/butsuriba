# P58-1 共通の上極板をもつ2つのコンデンサー（直列）と誘電体板
import sympy as sp, numpy as np, math
from scipy.integrate import solve_ivp
e0,w,l,d,er,x,V,m=sp.symbols('epsilon0 w l d epsilon_r x V m',positive=True)
C0=e0*w*l/d   # 長さ l の空のコンデンサー1個の容量
CA=e0*w/d*((l/2+x)+er*(l/2-x))
CB=e0*w/d*((l/2-x)+er*(l/2+x))
# (1) 並列
print('(1) d(CA+CB)/dx =',sp.simplify(sp.diff(CA+CB,x)))
Cs=sp.simplify(CA*CB/(CA+CB))
Cs3=sp.simplify(Cs.subs(er,3))
print('(2) C(x) eps_r=3:',sp.factor(Cs3), ' / C0 =',sp.simplify(Cs3/C0))
Ueff=-sp.Rational(1,2)*Cs3*V**2
kV=sp.simplify(sp.diff(Ueff,x,2)); print('   k_V =',kV,' (C0V^2/l^2 =',sp.simplify(C0*V**2/l**2),')')
print('   d^3Ueff/dx^3=',sp.simplify(sp.diff(Ueff,x,3)))
Q=Cs3.subs(x,0)*V
UQ=Q**2/(2*Cs3)
kQ=sp.simplify(sp.diff(UQ,x,2).subs(x,0)); print('(3) k_Q at 0 =',kQ)
# 一般の er でも一致するか
CsG=Cs; QG=CsG.subs(x,0)*V
print('   general er: kV-kQ =',sp.simplify(sp.diff(-CsG*V**2/2,x,2).subs(x,0)-sp.diff(QG**2/(2*CsG),x,2).subs(x,0)))
# (4) x0 = l/2 から
vV=sp.sqrt(2*(Ueff.subs(x,l/2)-Ueff.subs(x,0))/m)
vQ=sp.sqrt(2*(UQ.subs(x,l/2)-UQ.subs(x,0))/m)
print('(4) vV=',sp.simplify(vV/sp.sqrt(C0/m)/V),'V sqrt(C0/m); vQ=',sp.simplify(vQ/sp.sqrt(C0/m)/V),' ratio',sp.simplify(vQ/vV))
# 電池の仕事 l/2 -> 0
Wb=V*(Cs3.subs(x,0)-Cs3.subs(x,l/2))*V
dUE=sp.Rational(1,2)*V**2*(Cs3.subs(x,0)-Cs3.subs(x,l/2))
print('   battery work',sp.simplify(Wb/C0/V**2),' dUE',sp.simplify(dUE/C0/V**2))
# 数値：電池接続時は厳密に単振動 → 周期 2π l sqrt(m/C0)/V
c0,ll,VV,mm=1.0,1.0,1.0,1.0
F=lambda xx: -c0*VV**2*xx/ll**2   # -dUeff/dx
so=solve_ivp(lambda t,y:[y[1],F(y[0])/mm],[0,20],[0.5,0],rtol=1e-12,atol=1e-12,dense_output=True)
t=np.linspace(0,20,200001); X=so.sol(t)[0]; zc=t[1:][(X[:-1]>0)&(X[1:]<=0)]
print('numeric period V',(zc[1]-zc[0]) if len(zc)>1 else None, ' theory',2*math.pi)
# 力を局所的に（端での引き込み力）求めて比較：A 内に入る向きの力 = 1/2 VA^2 (er-1) e0 w/d
xx=sp.symbols('xx')
VA=V*CB/(CA+CB); VB=V*CA/(CA+CB)
Floc=sp.Rational(1,2)*(er-1)*e0*w/d*(VB**2-VA**2)  # +x 向き（Bへ入る向き）
print('local force - (-dUeff/dx):',sp.simplify(Floc-(-sp.diff(-Cs*V**2/2,x))))
# 電荷一定の場合の数値積分（C0=V=l=m=1）：U = 1/(2(1-x^2))
FQ=lambda xx: -xx/(1-xx**2)**2
ev=lambda t,y:y[0]; ev.terminal=True; ev.direction=-1
so=solve_ivp(lambda t,y:[y[1],FQ(y[0])],[0,20],[0.5,0],events=ev,rtol=1e-12,atol=1e-12)
print('numeric vQ at center',abs(so.y_events[0][0][1]),' theory',1/math.sqrt(3))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
# 極板の電気量と電位の連立方程式から解き、誘電体板の端で受ける力（極板ごとの電圧で決まる）で運動方程式を積分する
_k=sp.symbols('C_0',positive=True)
_vals=[{_k:1.3,V:2.1,m:.8,l:1.7,x:.31},{_k:.6,V:3.3,m:1.9,l:.9,x:-.23}]
def _caps(s,X):                                               # 区間の重なりから容量を求める（C0/l = ε0 w/d）
    L=s[l]; lap=lambda a,b: max(0,min(b,X+L/2)-max(a,X-L/2)); g=s[_k]/L
    return g*(L+2*lap(-L,0)), g*(L+2*lap(0,L))
def _volt(s,X,mode):                                          # A, B と P の電位差 vA, vB と A の電気量
    ca,cb=_caps(s,X); g=ca+cb
    if mode=='par': return 1.0,1.0,ca
    # P の電気量の和 0：ca vA + cb vB = 0
    if mode=='V': vA,vB=np.linalg.solve([[ca,cb],[1,-1]],[0,s[V]])
    else: vA,vB=mode/ca,-mode/cb                              # 電荷一定（A に mode，B に −mode）
    return vA,vB,ca*vA
def _force(s,X,mode):
    vA,vB,_=_volt(s,X,mode); return .5*2*s[_k]/s[l]*(vB**2-vA**2)      # (εr−1)ε0w/d = 2C0/l
def _en(s,X,mode): ca,cb=_caps(s,X); vA,vB,_=_volt(s,X,mode); return .5*ca*vA**2+.5*cb*vB**2
_tex=[]
for _s in _vals:
    _K,_V,_m,_l,_x=[_s[q] for q in (_k,V,m,l,x)]; _Q0=_volt(_s,0,'V')[2]
    for _X in np.linspace(-_l/2,_l/2,41):
        assert abs(_force(_s,_X,'par'))<1e-12                                        # (1) どこでも 0
        assert _ok(sum(_caps(_s,_X)),4*_K)
        assert _ok(_volt(_s,_X,'V')[2]/_V,_K*(1-_X**2/_l**2))                         # (2)(i)
        assert _ok(_force(_s,_X,'V'),-_K*_V**2/_l**2*_X)                              # (2)(ii) 範囲全体で比例
        if abs(_X)>1e-9:
            assert abs(_force(_s,_X,_Q0))>abs(_force(_s,_X,'V')) and _force(_s,_X,_Q0)*_X<0
    def _go(x0,mode):                                         # x0 で放してから中央を通るまでの時間・速さ
        e=lambda t,y:y[0]; e.terminal=True
        o=solve_ivp(lambda t,y:[y[1],_force(_s,y[0],mode)/_m],[0,50],[x0,0],events=e,rtol=1e-11,atol=1e-14)
        return o.t_events[0][0],abs(o.y_events[0][0][1])
    _tV,_uV=_go(_l/2,'V'); _tQ,_uQ=_go(_l/2,_Q0); _tq,_=_go(_l*1e-3,_Q0); _tv,_=_go(_l*.2,'V')
    _wV,_wQ=math.pi/2/_tV,math.pi/2/_tq
    assert _ok(_tv,_tV) and _ok(_wQ,_wV,1e-5) and _tQ<_tV and _uQ>_uV
    _W=_V*(_volt(_s,0,'V')[2]-_volt(_s,_l/2,'V')[2]); _dU=_en(_s,0,'V')-_en(_s,_l/2,'V')
    assert _ok(_W,_dU+.5*_m*_uV**2) and _ok(_en(_s,_l/2,_Q0)-_en(_s,0,_Q0),.5*_m*_uQ**2)     # エネルギー収支
    # 記述欄の式（名前、計算、答え）
    _r=math.sqrt(_K/_m)
    for _n,_c,_f in [('2 C(x)',_volt(_s,_x,'V')[2]/_V,_K*(1-_x**2/_l**2)), ('2 力',_force(_s,_x,'V'),-_K*_V**2/_l**2*_x), ('2 ωV',_wV,_V/_l*_r),
                     ('4 vV',_uV,_V/2*_r), ('4 vQ',_uQ,_V*math.sqrt(_K/(3*_m))), ('4 W',_W,_K*_V**2/4)]:
        assert _ok(_c,_f),(_n,_c,_f)
    _f=_wV; assert _ok(_wQ,_f,1e-5),'3 ωQ'
print('PHY-CAP-009：答えの式 6 つと (1) 0，(3) ωQ=ωV に一致')
check(__file__, [('1',1,lambda s:_force(s,s[x],'par'))], vals=_vals)      # (1) は採点欄がある（値が 0 なので mutate_answers では試せない）

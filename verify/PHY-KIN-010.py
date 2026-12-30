# J004-1 検証：エレベーター内の台から飛び出す小球の斜面上の到達距離（加速度が飛び出しの瞬間に切り替わる場合）
import sympy as sp, numpy as np
from scipy.integrate import solve_ivp
H,g,a,th,v0,t=sp.symbols('H g a theta v0 t',positive=True)
def CQ(vC2,geff):
    vC=sp.sqrt(vC2); T=2*vC*sp.tan(th)/geff; return sp.simplify(vC*T/sp.cos(th))
base=CQ(2*g*H,g); print('(1)',base)
print('(2) a all along:',sp.simplify(CQ(2*(g+a)*H,g+a)))
print('(3) switch on at C:',sp.simplify(CQ(2*g*H,g+a)/base))
print('(4) switch off at C:',sp.simplify(CQ(2*(g+a)*H,g)/base))
# 着地時の速度の向き：tan(phi)=2 tan(theta)（初速によらない）
vC=sp.symbols('v_C',positive=True); ge=sp.symbols('g_e',positive=True)
T=2*vC*sp.tan(th)/ge; print('vy/vx at Q =',sp.simplify(ge*T/vC))
# (5) a を求める逆問題: 比 = 3/4 となるのは (3)型で g/(g+a)=3/4 -> a=g/3
print('(5) a:',sp.solve(sp.Eq(g/(g+a),sp.Rational(3,4)),a))
# 数値：地上系でエレベーターの運動と小球の運動を積分し，斜面との交点を求める
gn,Hn,thn,an=9.8,0.5,np.radians(30),3.0
def run(a_slide,a_fly):
    # 滑走部はエレベーター系でエネルギー保存 vC^2 = 2(g+a_slide)H（なめらかな曲面）
    vCn=np.sqrt(2*(gn+a_slide)*Hn)
    # 地上系：時刻0で C を水平に飛び出す。エレベーター速度 U0 は任意(=1.3)とし，以後加速度 a_fly
    U0=1.3
    def rhs(t,y):
        # y = [xb, yb, vxb, vyb, ye, vye]
        return [y[2],y[3],0,-gn,y[5],a_fly]
    def hit(t,y):
        # 斜面（エレベーター内）：C を原点に下向き tan(theta)
        xr=y[0]; yr=y[1]-y[4]
        return yr + np.tan(thn)*xr if t>1e-9 else 1
    hit.terminal=True; hit.direction=-1
    s=solve_ivp(rhs,[0,5],[0,0,vCn,U0,0,U0],events=hit,rtol=1e-11,atol=1e-12)
    te=s.t_events[0][0]; y=s.y_events[0][0]; xr=y[0]
    return xr/np.cos(thn)
b=run(0,0); print('numeric base',b,' formula',4*Hn*np.tan(thn)/np.cos(thn))
print('numeric (2)',run(an,an)/b,' (3)',run(0,an)/b,' formula',gn/(gn+an),' (4)',run(an,0)/b,' formula',(gn+an)/gn)

# 登録した答えとの照合（地上から見て、台の上の運動も飛行も運動方程式を数値積分する。慣性力・エネルギー保存・上の CQ の式は使わない）
from scipy.optimize import brentq
def _cq(G,h,q,A1,A2):                          # A1：台の上、A2：飛行中のエレベーターの加速度（上向き正）。(CQ, tanφ, C での速さ) を返す
    w=1.7*h                                    # 曲面 y=h(x/w)^2 (−w≦x≦0) の下端 B から水平面 BC（長さ .6h）
    f1=lambda x:2*h*x/w**2 if x<0 else 0.
    f2=lambda x:2*h/w**2 if x<0 else 0.
    def slide(t,y):                            # 台からの力は面に垂直：接線方向の運動方程式 x''+(f'x''+f''x'^2+A1+G)f'=0
        x,u=y; return [u,-(f2(x)*u*u+A1+G)*f1(x)/(1+f1(x)**2)]
    B=lambda t,y:y[0]; B.terminal=True; B.direction=1
    s=solve_ivp(slide,[0,1e3],[-w,0.],events=B,rtol=1e-11,atol=1e-13); tB,u=s.t[-1],s.y[1,-1]
    tC=tB+.6*h/u; U=.83+A1*tC                  # BC は等速。エレベーターの速度は連続（始めの速度 .83 は任意）
    fly=lambda t,y:[y[2],y[3],0.,-G,y[5],A2]   # 地上系：小球 (x,y,vx,vy)、台の C の高さと速度
    hit=lambda t,y:y[1]-y[4]+np.tan(q)*y[0] if t>1e-9 else 1.
    hit.terminal=True; hit.direction=-1
    s=solve_ivp(fly,[0,1e3],[0.,0.,u,U,0.,U],events=hit,rtol=1e-11,atol=1e-13); x,y,a_,b_,ye,ve=s.y[:,-1]
    return np.hypot(x,y-ye),(ve-b_)/a_,u
_tex=[]
for _G,_h,_q,_A in ((9.8,.53,.47,2.9),(6.1,1.37,.81,4.3)):      # g, H, θ, a（きりの悪い値の組2つ）
    _b0,_tan,_=_cq(_G,_h,_q,0,0); _F=4*_h*np.tan(_q)/np.cos(_q)
    _tex+=[('1 CQ',_b0,_F),('1 tanφ',_tan,2*np.tan(_q)),('2 CQ',_cq(_G,_h,_q,_A,_A)[0],_F),
           ('3 倍率',_cq(_G,_h,_q,0,_A)[0]/_b0,_G/(_G+_A)),('4 倍率',_cq(_G,_h,_q,_A,0)[0]/_b0,(_G+_A)/_G)]
    _r=lambda k:_cq(_G,_h,_q,-k*_G,k*_G)[0]/_b0-.5            # (5) a=kg を 0<k<1 で走査して、すべての解を探す
    _ks=np.linspace(.01,.97,25); _y=[_r(k) for k in _ks]; _z=[brentq(_r,p,q_,xtol=1e-11) for p,q_,u_,w_ in zip(_ks,_ks[1:],_y,_y[1:]) if u_*w_<0]
    assert len(_z)==1,_z; _tex.append(('5 a/g',_z[0],1/3))
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-6*_a,(_n,_c,_a)     # 名前、計算、答え
print('PHY-KIN-010：答えの式',len(_tex),'個と一致')

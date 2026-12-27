# K20241-1: pendulum A with spring at lever arm (omega_A=2w), pendulum B mass m/3 (omega_B=w)
import numpy as np, sympy as sp
from scipy.integrate import solve_ivp
# symbolic: lever arm
m,g,L,k,d,x=sp.symbols('m g L k d x',positive=True)
# torque balance on massless rod about S: F*L = k*(d x/L)*d
F=k*d**2*x/L**2
wA2=sp.simplify((m*g/L*x+F)/(m*x)); print('wA^2=',wA2)
dsol=sp.solve(sp.Eq(wA2,4*g/L),d); print('d=',dsol)
# pivot horizontal force: rod horizontal balance: F - k d x/L + H = 0
H=sp.simplify(k*d*x/L-F); print('H=',sp.factor(H))
# collision
v=sp.symbols('v',positive=True); M=m/3
vA,vB=sp.symbols('vA vB')
sol=sp.solve([sp.Eq(m*vA+M*vB,M*(-v)),sp.Eq(m*vA**2+M*vB**2,M*v**2)],[vA,vB],dict=True)
print(sol)
# combined omega
w=sp.symbols('omega',positive=True)
wc2=(m*4*w**2+M*w**2)/(m+M); print('wc^2=',sp.simplify(wc2))
N_B=sp.simplify(M*(-wc2*x+w**2*x)); print('N on B (rightward) =',N_B)
# 2nd collision at origin A:+v/2, B:-v/2
sol2=sp.solve([sp.Eq(m*vA+M*vB,m*v/2+M*(-v/2)),sp.Eq(m*vA**2+M*vB**2,m*(v/2)**2+M*(v/2)**2)],[vA,vB],dict=True)
print(sol2)
# numeric penalty simulation
wn=1.0; mn=1.0; Mn=mn/3; vn=1.0; Kc=4e6
def rhs(t,y):
    xa,xb,va,vb=y
    pen=Kc*(xa-xb) if xa>xb else 0.0
    return [va,vb,(-mn*4*wn**2*xa-pen)/mn,(-Mn*wn**2*xb+pen)/Mn]
T_th=3*np.pi/wn+2*np.pi/(np.sqrt(13)*wn)
s=solve_ivp(rhs,[0,2.2*T_th],[0,0,0,-vn],rtol=1e-10,atol=1e-12,max_step=1e-3,dense_output=True)
print('T theory',T_th)
for tt in [np.pi,np.pi+np.pi/np.sqrt(13)*2/2*1,T_th,2*T_th]:
    print('t=%.4f'%tt, s.sol(tt))
# times of contact phase: find interval where |xa-xb|<1e-4 and both nonzero
ts=np.linspace(0,T_th,200001); Y=s.sol(ts)
gap=Y[1]-Y[0]
cont=ts[(np.abs(gap)<2e-5)&(np.abs(Y[0])>1e-3)]
print('contact from',cont.min(),'to',cont.max(),' theory',np.pi,np.pi+np.pi/np.sqrt(13))
print('min gap over cycle',gap.min())
print('A leftmost',Y[0].min(),' theory -v/(4w)?',-vn/4, ' contact-phase amplitude', (vn/2)/np.sqrt(13/4))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_xA,_P,_z=sp.symbols('x_A _P _z')
_Fr=sp.solve(sp.Eq(-(k*d*_xA/L)*d-_P*L,0),_P)[0]              # 棒のモーメント：ばねの力と、おもりからの反作用 -P
_wA=sp.sqrt(sp.simplify(-(-m*g*_xA/L+_Fr)/(m*_xA))); _d=[_q for _q in sp.solve(sp.Eq(_wA**2,4*g/L),d)][0]
_col=lambda a,b: [(_q[vA],_q[vB]) for _q in sp.solve([sp.Eq(m*vA+M*vB,m*a+M*b),sp.Eq(vA-vB,-(a-b))],[vA,vB],dict=True)][0]      # 反発係数 1
_a1,_b1=_col(0,-v)
_t=sp.symbols('_t',positive=True); _xa,_xb=_a1/(2*w)*sp.sin(2*w*_t),_b1/w*sp.sin(w*_t)      # 離れている間の単振動（2ω と ω）
_t1=sp.pi/w; _va,_vb=[sp.simplify(sp.diff(_q,_t).subs(_t,_t1)) for _q in (_xa,_xb)]
_wc=sp.sqrt(sp.simplify((m*4*w**2+M*w**2)/(m+M))); _N=sp.simplify(M*(-_wc**2*x)+M*w**2*x)     # 一体の運動、B の運動方程式
_tc=sp.pi/_wc                                                # 原点から左へ振れて原点に戻る
_a2,_b2=_col(-_va,-_vb)                                      # 離れてから π/ω 後（A は1往復、B は半往復）の衝突
_a3,_b3=_col(*[sp.simplify(sp.diff(_q,_t).subs(_t,_t1)) for _q in (-_va/(2*w)*sp.sin(2*w*_t),-_vb/w*sp.sin(w*_t))])
assert _a3==0 and sp.simplify(_b3-v)==0                      # A は静止、B は右へ v → 半周期後に左向き v で初めに戻る
_T=(_t1+_tc+_t1+sp.pi/w).subs(w,sp.sqrt(g/L))
_vals=[{m:.6,g:9.8,L:.83,k:41,d:.37,_xA:.021,v:.31,w:2.7,x:-.043}, {m:1.7,g:9.8,L:1.6,k:87,d:1.1,_xA:-.034,v:.12,w:1.3,x:-.017}]
_am=sp.Max(sp.Abs(_va)/_wc,sp.Abs(_a1)/(2*w)).subs(w,sp.sqrt(g/L))      # 接触中の振幅と、離れているときの振幅の大きい方
check(__file__, [('1','棒から受ける力',_Fr), ('2','Aの速さ',-_a1), ('2','Bの速さ',_b1), ('3','N',_N), ('4','T',_T), ('5','変位の大きさ',_am)], vals=_vals)
_tex=[('1 ωA',_wA,sp.sqrt(g/L+k*d**2/(m*L**2))), ('1 d',_d,sp.sqrt(3*m*g*L/k)), ('3 t1',_t1.subs(w,sp.sqrt(g/L)),sp.pi*sp.sqrt(L/g)),
      ('3 直前の A',_va,-v/2), ('3 直前の B',_vb,-v/2), ('3 接している時間',_tc.subs(w,sp.sqrt(g/L)),2*sp.pi/sp.sqrt(13)*sp.sqrt(L/g))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert all(((_xb-_xa).subs({_t:_q*sp.pi/w}).subs(_vals[0]))>0 for _q in np.linspace(.01,.99,60)) and _N.subs(_vals[0])>0      # 途中で接しない、押す向き
# 数値積分（かたいばねで代用した接触。g=L=1）
_n={g:1,L:1,v:1,w:1,m:1}; _Tn=float(_T.subs(_n)); assert np.abs(s.sol(_Tn)-[0,0,0,-1]).max()<3e-3
assert _ok(-Y[0].min(),_am.subs(_n),1e-3) and (gap[(ts>.01)&(ts<np.pi-.01)]>0).all()
_a,_b=float(_t1.subs(_n)),float((_t1+_tc).subs(_n))            # t1 から接している時間の間だけ、2つの位置がそろう
assert np.abs(gap[(ts>_a)&(ts<_b)]).max()<5e-4 and gap[(ts>_b+.1)&(ts<_b+.2)].min()>5e-4 and gap[(ts>_a-.2)&(ts<_a-.1)].min()>5e-4

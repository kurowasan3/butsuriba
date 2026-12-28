# P69-1 rectangular frame with current near long straight wire
import sympy as sp
mu,I1,I2,L,w,r,a,F0,x=sp.symbols('mu0 I1 I2 L w r a F0 x',positive=True)
B=lambda s: mu*I1/(2*sp.pi*s)
Fnet=I2*L*(B(r)-B(r+w))           # attraction
print('F(r)=',sp.simplify(Fnet))
# (2) F(a)/F(2a)=3 -> w
sol=sp.solve(sp.Eq(Fnet.subs(r,a)/Fnet.subs(r,2*a),3),w); print('w=',sol)
wv=sol[0]
mu_sol=sp.solve(sp.Eq(Fnet.subs({r:a,w:wv}),F0),mu); print('mu0=',mu_sol)
# flux via integral
Phi=sp.integrate(B(x)*L,(x,r,r+w)); print('Phi=',sp.simplify(Phi))
print('F == -I2 dPhi/dr ?',sp.simplify(Fnet+I2*sp.diff(Phi,r))==0)
# (3) external work to move from r=a to infinity (quasi-static) = integral of F dr
W=sp.integrate(Fnet.subs(w,wv),(r,a,sp.oo)); print('W=',sp.simplify(W), ' I2*Phi(a)=',sp.simplify(I2*Phi.subs({r:a,w:wv})))
print('W in F0:',sp.simplify(W.subs(mu,mu_sol[0])))
# (4) battery-2 energy saving = int eps*I2 dt with eps=-dPhi/dt -> I2*(Phi(a)-0)
# (5) mutual inductance M=Phi/I1 ; battery-1 saving = I1*Delta(M I2) = same
M=Phi/I1; print('battery1 saving', sp.simplify(I1*(M*I2).subs({r:a,w:wv})))
# energy: Wext + decrease of M I1 I2 = savings of both batteries
print('balance', sp.simplify(W + (M*I1*I2).subs({r:a,w:wv}) - 2*I2*Phi.subs({r:a,w:wv})))

# 登録した答えとの照合
import sys, pathlib, numpy as np; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
from scipy.integrate import quad
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_X,_Y,_Z=sp.eye(3).col(0),sp.eye(3).col(1),sp.eye(3).col(2); _t=sp.symbols('_t',positive=True)
_Bv=lambda s: mu*I1/(2*sp.pi*s)*_Y.cross(_X)                  # P は +y 向きの電流、枠は x>0 側（図の向き）
_side=[(_Y,r,None,L), (_X,None,r,w), (-_Y,r+w,None,L), (-_X,None,r,w)]      # 辺 ab, bc, cd, da の向き・位置・長さ
def _line(g): return sum((sp.Matrix([1])*0+sp.Matrix([sp.integrate(g(u,x0 if x0 is not None else _t),(_t,0,n) if x0 is not None else (_t,s0,s0+n))]) for u,x0,s0,n in _side),sp.zeros(1,1))[0]
_Fx,_Fy=[sp.simplify(_line(lambda u,s,k=k: I2*u.cross(_Bv(s))[k])) for k in (0,1)]
assert _Fy==0; _F=-_Fx                                        # 引力を正
_vals=[{mu:1.7,I1:2.3,I2:.9,L:1.4,w:.57,r:.38,a:.81,F0:3.1}, {mu:.6,I1:1.1,I2:3.7,L:.52,w:1.9,r:1.23,a:.29,F0:.77}]
assert all(float(_F.subs(_s))>0 for _s in _vals)              # P に引き寄せられる
_w=sp.solve(sp.Eq(_F.subs(r,a),3*_F.subs(r,2*a)),w); assert len(_w)==1
_mu=sp.solve(sp.Eq(_F.subs({r:a,w:_w[0]}),F0),mu)[0]
_W=sp.simplify(sp.integrate(sp.simplify(_F.subs(w,_w[0]).subs(mu,_mu)),(r,a,sp.oo)))      # 外力の仕事
_em=sp.simplify(_line(lambda u,s: _X.cross(_Bv(s)).dot(u)))   # 枠が +x に速さ1で動くときの起電力（I2 の向きが正）
assert all(float(_em.subs(_s))>0 for _s in _vals)             # (4) I2 を強める
_dW2=-sp.integrate(sp.simplify((I2*_em).subs(w,_w[0]).subs(mu,_mu)),(r,a,sp.oo))          # 枠の電池の仕事の変化
assert all(float(_dW2.subs(_s))<0 for _s in _vals)
check(__file__, [('1','F(r)',_F), ('2','w',_w[0]), ('2','μ_0',_mu), ('3','W',_W), ('4','差の大きさ',-_dW2)], vals=_vals)
assert sp.simplify(-_F-I2*sp.diff(Phi,r))==0                  # (3) 力の仕事 −FΔr = I2ΔΦ
# (5) 枠の電流が P の回路（遠方で閉じる）につくる磁束を、P に沿ったベクトルポテンシャルの線積分で求める（相反性を使わない）
def _flux1(s,rr,ww):
    A=lambda yy,x: np.arcsinh((s[L]-yy)/x)+np.arcsinh(yy/x)
    g=lambda yy: A(yy,rr)-A(yy,rr+ww)
    c=s[L]/2; k=max(s[L],rr+ww); return s[mu]*s[I2]/(4*np.pi)*2*(quad(g,c,c+k,epsabs=1e-13)[0]+quad(g,c+k,c+300*k,epsabs=1e-13,limit=400)[0])
_rows=[]
for _s in _vals:
    _s=dict(_s); _s[mu]=float(_mu.subs(_s)); _wn=float(_w[0].subs(_s))
    _p=_flux1(_s,_s[a],_wn); assert _p>0                      # 正：P の電流 I1 の自分の磁束と同じ向き。遠ざけると減り、起電力は I1 を強める
    _rows.append((_s,_s[I1]*_p))
_tex=[('5 P の電池の減少',lambda s,p: p,2*F0*a*sp.log(2)), ('5 合計 2W',lambda s,p: p-float(_dW2.subs(s)),2*2*F0*a*sp.log(2)),
      ('5 磁場のエネルギーの減少 W',lambda s,p: p,2*F0*a*sp.log(2)), ('5 残り',lambda s,p: p-float(_dW2.subs(s))-float(_W.subs(s)),2*F0*a*sp.log(2))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s,_p in _rows: assert _ok(_f.subs(_s),_c(_s,_p),1e-4), _n      # 線積分は有限の長さで打ち切る
print('PHY-MAG-007：記述欄の式',len(_tex),'個と一致')

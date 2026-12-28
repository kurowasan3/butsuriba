# PHY-OPT-042 検証：点光源と目が軸上にあるときのCDの虹色の輪
import sympy as sp, numpy as np
from scipy.optimize import brentq
# (1) 基板内：n d (sin an + sin bn) と sin a = n sin an
n,d,an,bn=sp.symbols('n d alpha_n beta_n',positive=True)
print('(1)',sp.simplify(n*d*(sp.sin(an)+sp.sin(bn)) - d*(n*sp.sin(an)+n*sp.sin(bn))))
D=1.60e-3 # mm
def S(r,h): return r/np.hypot(r,h)
def ring(m,lam,a,b): # lam in mm
    return brentq(lambda r: S(r,a)+S(r,b)-m*lam/D, 1e-9, 1e4)
b=150.0
# (2) paraxial
r_,a_,b_,lam_,m_=sp.symbols('r a b lambda m',positive=True)
print('(2)', sp.solve(sp.Eq(r_/a_+r_/b_, m_*lam_/d), r_))
# (3) a so that red(0.64um) first order at r=40
sb=S(40,b); sa=0.64e-3/D - sb; a=40*np.sqrt(1-sa**2)/sa
print('(3) sin b',sb,' sin a',sa,' a=',a)
print('   paraxial a:', 1/(0.64e-3/(D*40)-1/b))
# (4)
for m,lam in [(1,0.40e-3),(1,0.64e-3),(2,0.40e-3),(2,0.64e-3)]:
    print('(4) m',m,'lam',lam,' r=',ring(m,lam,a,b))
# (5) a -> infinity
print('(5) parallel red r=', b*np.tan(np.arcsin(0.4)), ' violet', b*np.tan(np.arcsin(0.25)))
print('    a=b=150 red', ring(1,0.64e-3,150,150))
# 追加：r=58 mm に来る波長
lam2=(S(58,a)+S(58,b))*D/2; print('second order lam at r=58 (um)',lam2*1e3)
lamp=S(58,b)*D; print('parallel first order lam at r=58 (um)',lamp*1e3)
# 数値で光路差を直接計算して確認：隣り合う溝 r, r+D からの S->溝->Q 経路差
r=40.0; L=lambda rr: np.hypot(rr,a)+np.hypot(rr,b)
print('path diff / lam (should be 1):',(L(r+D)-L(r))/0.64e-3)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_l=lambda r_,h_: sp.sqrt(r_**2+h_**2)
_dL=sp.diff(_l(r_,a_)+_l(r_,b_),r_)                          # S→溝→Q の経路の長さの r についての変化率（＝sinα+sinβ）
_rp=sp.solve(sp.Eq(d*sp.diff(_dL,r_).subs(r_,0)*r_,m_*lam_),r_)[0]      # r の1次の係数だけを残す
_dn=sp.lambdify((r_,a_,b_),_dL)
_sg=lambda v_,k_: float('%.*g'%(k_,v_))                     # 有効数字 k 桁に丸める
_a3=brentq(lambda q_: D*_dn(40.,q_,b)-.64e-3,10,1e5,xtol=1e-10)
_a3p=brentq(lambda q_: float(_rp.subs({m_:1,lam_:.64e-3,d:D,b_:b,a_:q_}))-40,10,1e5)
_rg=lambda m__,lm,A_: brentq(lambda q_: D*_dn(q_,A_,b)-m__*lm,1e-9,1e4)
_lm=lambda m__,r__,A_: D*_dn(r__,A_,b)/m__*1e3               # r に見える m 次の波長 (μm)
_far=1e9                                                  # 平行光：光源を十分遠くに
check(__file__, [('2','r',_rp), ('3','a',_sg(_a3,3)), ('3','近似式による a',_sg(_a3p,3)),
      ('4','1次の輪の r の最小値',_sg(_rg(1,.40e-3,_a3),2)), ('4','1次の輪の r の最大値',_sg(_rg(1,.64e-3,_a3),2)),
      ('5','見える最長の波長',_sg(_lm(1,58.,_far),2))],
      vals=[{a_:271.,b_:143.,d:1.63e-3,m_:1,lam_:.47e-3},{a_:333.,b_:187.,d:1.47e-3,m_:2,lam_:.59e-3}])
# 記録面を細かく走査：見える次数・波長（0.40〜0.64 μm）・範囲
def _vis(m__,A_):
    q_=np.linspace(23,58,35001); w_=np.array(_dn(q_,A_,b))*D/m__*1e3; k_=(w_>=.40)&(w_<=.64); return (q_[k_].min(),q_[k_].max(),w_[k_].min(),w_[k_].max()) if k_.any() else None
_v1,_v2,_v3,_p1=_vis(1,_a3),_vis(2,_a3),_vis(3,_a3),_vis(1,_far)
assert [_sg(q_,2) for q_ in _v1]==[25,40,.40,.64] and [_sg(q_,2) for q_ in _v2]==[51,58,.40,.45] and _v3 is None
assert [_sg(q_,2) for q_ in _p1[2:]]==[.40,.58] and _p1[1]>57.99 and _rg(1,.64e-3,_far)>58 and _vis(2,_far) is None      # 赤は記録面の外
assert all(_rg(1,q_,_far)>_rg(1,q_,_a3) for q_ in (.40e-3,.5e-3,.64e-3))      # 平行光のほうが輪は外へ広がる
# (1) 基板内：境界でのスネルの法則 sinα=n sinα_n を入れた光路差が n によらず、経路の長さの差とも一致
for _n in (1.33,1.55):
    _sa,_sb=S(40,_a3),S(40,b); _in=_n*D*(np.sin(np.arcsin(_sa/_n))+np.sin(np.arcsin(_sb/_n))); assert abs(_in/.64e-3-1)<1e-9
assert abs((np.hypot(40+D/2,_a3)+np.hypot(40+D/2,b)-np.hypot(40-D/2,_a3)-np.hypot(40-D/2,b))/.64e-3-1)<1e-8
_q=2e-6; assert abs(ring(1,_q*D,_a3,b)/float(_rp.subs({m_:1,lam_:_q*D,d:D,a_:_a3,b_:b}))-1)<1e-6      # 近似式は r→0 で厳密な輪に一致
print('PHY-OPT-042：a=%.2f、1次 %.2f〜%.2f mm、2次 %.2f mm〜（縁で %.4f μm）、平行光 %.4f μm まで'%(_a3,_v1[0],_v1[1],_v2[0],_v2[3],_lm(1,58.,_far)))

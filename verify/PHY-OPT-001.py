# M73-1 検証：スラブ型光導波路の受光角と到達時間の広がり（入射側媒質で場合分け）
import sympy as sp, numpy as np
n0,n1,n2,l,c,al=sp.symbols('n0 n1 n2 l c alpha',positive=True)
# 入射角alpha -> 内部屈折角beta: n0 sin a = n1 sin b; 側面入射角 90-b > 臨界角
sinb=n0*sp.sin(al)/n1
cond=sp.simplify(n1**2*(1-sinb**2)-n2**2)   # cos^2 b > (n2/n1)^2
print('TIR condition: n1^2 cos^2b - n2^2 =',sp.expand(cond),'>0  <=> n0^2 sin^2 a < n1^2-n2^2')
t=lambda cb: n1*l/(c*cb)
dtA=sp.simplify(t(n2/n1)-t(1)); dtB=sp.simplify(t(sp.sqrt(n1**2-n0**2)/n1)-t(1))
print('case n0>=sqrt(n1^2-n2^2):',dtA); print('case n0<sqrt:',dtB)
# 数値：alpha を走査して導波される光線の最大到達時間を直接探す
def spread(n0v,n1v,n2v,lv=1e3,cv=3e8):
    a=np.linspace(0,np.pi/2*0.999999,2000001)
    sb=n0v*np.sin(a)/n1v; ok=sb<1
    cb=np.sqrt(1-sb[ok]**2)
    guided=cb>n2v/n1v   # 側面入射角の正弦 cos b > n2/n1
    tt=n1v*lv/(cv*cb[guided])
    return tt.max()-tt.min()
for n0v in [1.00,1.33]:
    print(n0v,'sqrt(n1^2-n2^2)=',np.sqrt(1.6**2-1.2**2),'num dt=',spread(n0v,1.6,1.2))
print('formula air:',1.6*1e3/3e8*(1.6/np.sqrt(1.6**2-1)-1),' water:',1.6*1e3/3e8*(1.6/1.2-1))
# (4) 受光角
print('alpha_max water deg:',np.degrees(np.arcsin(np.sqrt(1.12)/1.33)))
# 比
print('ratio water/air:',(1.6/1.2-1)/(1.6/np.sqrt(1.56)-1))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_r2=lambda z: float(f'{float(z):.1e}')                         # 有効数字2桁に丸める
_be=sp.symbols('beta',positive=True)
_tb=l/(c/n1*sp.cos(_be))                                       # 光の速さ c/n1 の軸方向の成分で l を進む
_dt=lambda sa: sp.simplify((_tb.subs(sp.cos(_be),sp.sqrt(1-(n0*sa/n1)**2)))-_tb.subs(_be,0))      # sin α=sa のときの軸光線との差
_sc=sp.sqrt(sp.solve(sp.expand(cond).subs(sp.sin(al)**2,sp.Symbol('S')),sp.Symbol('S'))[0])        # 臨界の sin α
_dA,_dB=_dt(_sc),_dt(1)                                        # 臨界で切れる場合、α→90° まで入る場合
_num=lambda ex,n0v: ex.subs({n0:n0v,n1:1.6,n2:1.2,l:1000,c:3e8})
_vals=[{n0:1.31,n1:1.63,n2:1.27,l:730.,c:2.9e8,_be:.37},{n0:1.02,n1:1.71,n2:1.21,l:41.,c:3.1e8,_be:.52}]
check(__file__, [('2','時間',_tb), ('3',1,_dA), ('3',2,_dB), ('4','空気',_r2(_num(_dB,1.0))), ('4','水',_r2(_num(_dA,1.33)))], vals=_vals)
def _guided(n0v,n1v,n2v,a):                                    # スネルの法則と臨界角だけで、導波されるかを見る
    b_=np.arcsin(np.clip(n0v*np.sin(a)/n1v,0,1)); return (n0v*np.sin(a)<n1v)&(np.pi/2-b_>np.arcsin(n2v/n1v)),b_
_a=np.linspace(0,np.pi/2*0.9999999,200003)
def _spr(n0v,n1v,n2v,lv,cv):
    g_,b_=_guided(n0v,n1v,n2v,_a); t_=n1v*lv/(cv*np.cos(b_[g_])); return t_.max()-t_.min()
for _n0,_n1,_n2 in [(1.31,1.63,1.27),(1.02,1.71,1.21),(1.0,1.6,1.2),(1.33,1.6,1.2),(1.7,1.6,1.2)]:
    _g=_guided(_n0,_n1,_n2,_a)[0]; _na=np.sqrt(_n1**2-_n2**2)
    assert np.sum(_g!=(_n0*np.sin(_a)<_na))<=1                 # (1) の条件（端の1点は丸め）
    assert _g.all()==(_na>=_n0)                                # 右辺が n0 以上なら、すべての α
    _w=(_dA if _n0>=_na else _dB).subs({n0:_n0,n1:_n1,n2:_n2,l:1000,c:3e8})      # (3) の場合分け
    assert abs(_spr(_n0,_n1,_n2,1000,3e8)/float(_w)-1)<1e-4
_n2s=np.arange(1.0,1.6,.0005); _sp=np.array([_spr(1.0,1.6,z,1000,3e8) for z in _n2s])     # (5) n2 を走査
_flat=np.abs(_sp/_sp[0]-1)<1e-7; _edge=_n2s[_flat].max()
assert _flat[:_flat.sum()].all() and abs(_edge-np.sqrt(1.56))<6e-4 and f'{_edge:.2f}'=='1.25'

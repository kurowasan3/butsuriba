# M33-1 verification: ball on spring-supported plate, elastic, time-reversal "return" condition
import sympy as sp
import numpy as np
from scipy.optimize import brentq

m, M, k, g, h = sp.symbols('m M k g h', positive=True)
v0 = sp.sqrt(2*g*h)
v = (m-M)/(m+M)*v0          # ball after (down positive)
V = 2*m/(m+M)*v0            # plate after
# check momentum and e=1
print('momentum:', sp.simplify(m*v + M*V - m*v0), ' e:', sp.simplify((V - v)/v0))
A = V*sp.sqrt(M/k)
print('(2) amplitude =', sp.simplify(A))
cond = sp.Eq(2*(-v)/g, sp.pi*sp.sqrt(M/k))
hsol = sp.solve(cond, h)
print('(3) h =', [sp.factor(s) for s in hsol])
# second collision: ball +|v| (down), plate -V (up)
vb, vp = sp.symbols('vb vp')
s2 = sp.solve([sp.Eq(m*vb + M*vp, m*(-v) + M*(-V)), sp.Eq(vp - vb, -((-V) - (-v)))], [vb, vp], dict=True)[0]
print('(4) after 2nd: ball', sp.simplify(s2[vb]/v0), 'v0 ; plate', sp.simplify(s2[vp]))

# ---------- numerical event simulation (down positive, origin = plate equilibrium = collision point) ----------
def simulate(mv, Mv, kv, gv, hv, tmax_factor=3.0):
    w = np.sqrt(kv/Mv)
    # state: ball position yb (down +), vb ; plate xp, vp. Ball starts at -hv at rest.
    t = 0.0; yb, vb = -hv, 0.0; xp, vp = 0.0, 0.0
    log = []
    T_end = tmax_factor*(2*np.sqrt(2*hv/gv) + np.pi/w)
    while t < T_end and len(log) < 6:
        def gap(tau):   # plate position - ball position (>0 : ball above plate)
            yb_t = yb + vb*tau + 0.5*gv*tau**2
            xp_t = xp*np.cos(w*tau) + vp/w*np.sin(w*tau)
            return xp_t - yb_t
        # find first root after small epsilon
        taus = np.linspace(1e-9, T_end, 400001)
        gv_ = np.array([gap(s) for s in taus[:1]])
        vals = gap(taus)
        idx = np.where(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]
        # also tangential/near-zero minima
        if len(idx) == 0:
            break
        i = idx[0]
        tau = brentq(gap, taus[i], taus[i+1], xtol=1e-14)
        yb_c = yb + vb*tau + 0.5*gv*tau**2; vb_c = vb + gv*tau
        xp_c = xp*np.cos(w*tau) + vp/w*np.sin(w*tau); vp_c = -xp*w*np.sin(w*tau) + vp*np.cos(w*tau)
        # elastic collision
        nb = ((mv-Mv)*vb_c + 2*Mv*vp_c)/(mv+Mv)
        np_ = ((Mv-mv)*vp_c + 2*mv*vb_c)/(mv+Mv)
        t += tau
        log.append((t, xp_c, vb_c, vp_c, nb, np_))
        yb, vb, xp, vp = yb_c, nb, xp_c, np_
    return log

for (mv, Mv, kv, gv) in [(1.0, 3.0, 100.0, 9.8), (0.5, 2.0, 40.0, 9.8)]:
    hv = float(hsol[0].subs({m: mv, M: Mv, k: kv, g: gv}))
    log = simulate(mv, Mv, kv, gv, hv)
    print(f'm={mv} M={Mv} k={kv}: h={hv:.6f}, v0={np.sqrt(2*gv*hv):.6f}')
    for e in log[:4]:
        print('   t=%.6f plate pos=%.2e ball v_in=%.6f plate v_in=%.6f -> ball %.6f plate %.6f' % e)
    per = 2*np.sqrt(2*hv/gv) + np.pi*np.sqrt(Mv/kv)
    print('   period formula', per, ' t(3rd)-t(1st)=', log[2][0]-log[0][0])

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_v0,_a,_b,_t=sp.symbols('v_0 _a _b _t',positive=True); _a,_b=sp.symbols('_a _b',real=True)
_vals=[{m:.7,M:2.3,k:61.0,g:9.8}, {m:1.1,M:1.9,k:37.0,g:9.8}]
for _s in _vals: _s[h]=float(hsol[0].subs(_s)); _s[_v0]=(2*_s[g]*_s[h])**.5        # (3) の h のとき（(4) の周期の条件）
_hit=lambda p,q: sp.solve([sp.Eq(m*_a+M*_b,m*p+M*q),sp.Eq(_b-_a,p-q)],[_a,_b],dict=True)[0]   # 運動量保存と e=1
_1=_hit(_v0,0); _X=sp.Function('_X')
_xp=sp.dsolve(sp.Eq(M*_X(_t).diff(_t,2),-k*_X(_t)),ics={_X(0):0,_X(_t).diff(_t).subs(_t,0):_1[_b]}).rhs   # 板の運動
_tb=sp.pi/sp.sqrt(k/M); _low=_xp.subs(_t,_tb/2)
for _s in _vals:                                             # _tb は初めて戻る時刻、その半分で最下点
    assert _ok(_xp.subs(_t,_tb).subs(_s),0) and _ok(sp.diff(_xp,_t).subs(_t,_tb/2).subs(_s),0)
    assert all(_xp.subs(_t,_tb*_q/20).subs(_s)>0 for _q in range(1,20))
_hq=sp.solve(sp.Eq(2*(-_1[_a].subs(_v0,v0))/g,_tb),h)[0]    # 小球が戻る時間 = 板が戻る時間
_2=_hit(-_1[_a],-_1[_b])                                     # 2回目：小球は下向き、板は上向き
_T=_tb+(2*(-_2[_a])/g).subs(_v0,v0)                          # 半周期 ＋ 小球が v0 で上がって戻る時間
check(__file__, [('1','小球の速度',_1[_a]), ('1','板の速度',_1[_b]), ('2','時間',_tb), ('3','h',_hq), ('4','板の速度',_2[_b]), ('4','周期',_T)], vals=_vals)
_tex=[('2 距離',_low,2*m*_v0/(M+m)*sp.sqrt(M/k)), ('4 小球の速度',_2[_a],-_v0)]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:                                             # 数値：衝突を追う（時刻, 板の位置, 衝突前の速度2つ, 衝突後の速度2つ）
    _g=simulate(*[_s[_q] for _q in (m,M,k,g,h)]); _V=_s[_v0]
    assert _ok(_g[0][4],_1[_a].subs(_s)) and _ok(_g[0][5],_1[_b].subs(_s)) and _ok(_g[1][0]-_g[0][0],_tb.subs(_s))
    assert abs(_g[1][1])<1e-9 and _ok(_g[1][4],-_V) and abs(_g[1][5])<1e-9*_V and _ok(_g[2][0]-_g[0][0],_T.subs(_s))
    assert abs(_g[2][1])<1e-9 and _ok(_g[2][4],_g[0][4]) and _ok(_g[2][5],_g[0][5])       # 1回目と同じ衝突を繰り返す

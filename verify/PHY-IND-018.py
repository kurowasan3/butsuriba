# T20072-1 magnets falling through ring stack: single, pair same orientation, pair opposite orientation
import sympy as sp
import numpy as np

z = sp.symbols('z', real=True)
a, b, Phi0, v, n, R, M, g = sp.symbols('a b Phi0 v n R M g', positive=True)
k = Phi0/(b - a)
Phi1 = sp.Piecewise((0, z < -b), (k*(z + b), z < -a), (Phi0, z <= a), (k*(b - z), z <= b), (0, True))
d = a + b


# exact: integrate (dPhi/dz)^2 piecewise on a fine partition using sympy with exact rationals
def J_exact(Phi, vals):
    Pn = Phi.subs(vals); bb, aa = vals[b], vals[a]; dd = aa + bb
    pts = sorted(set([-bb, -aa, aa, bb, -bb - dd, -aa - dd, aa - dd, bb - dd, -bb + dd, -aa + dd, aa + dd, bb + dd]))
    tot = 0
    for lo, hi in zip(pts[:-1], pts[1:]):
        mid = (lo + hi)/2
        slope = (Pn.subs(z, hi - (hi - lo)/1000) - Pn.subs(z, lo + (hi - lo)/1000))/((hi - lo)*sp.Rational(998, 1000))
        tot += sp.nsimplify(slope)**2*(hi - lo)
    return sp.nsimplify(tot)
for vals in ({a: 1, b: 3, Phi0: 2}, {a: sp.Rational(1, 2), b: sp.Rational(7, 3), Phi0: 5}):
    dn = d.subs(vals)
    unit = (2*k**2*(b - a)).subs(vals)
    print('J/(2k^2(b-a)) single, same, opposite =', [J_exact(F_, vals)/unit for F_ in (Phi1, Phi1 + Phi1.subs(z, z + d), Phi1 - Phi1.subs(z, z + d))])
# so J1 = 2Phi0^2/(b-a), Js = J1, Jo = 3 J1. Terminal speeds (mass*g*v = n v^2 J/R):
J1 = 2*Phi0**2/(b - a)
v1 = M*g*R/(n*J1); vs = 2*M*g*R/(n*J1); vo = 2*M*g*R/(n*3*J1)
print('v1 =', sp.simplify(v1), ' vs/v1 =', sp.simplify(vs/v1), ' vo/v1 =', sp.simplify(vo/v1))

# Independent check: discrete rings, current I_j = v*Phi'(Z_j)/R (EMF magnitude from flux rate), force on magnet = sum I_j * dPhi/dz
av, bv, P0v, Rv, nv, vv = 1.0, 3.0, 2.0, 0.5, 50.0, 0.7
kv = P0v/(bv - av)
def phi1(x):
    x = np.asarray(x, float)
    return np.where(x < -bv, 0, np.where(x < -av, kv*(x + bv), np.where(x <= av, P0v, np.where(x <= bv, kv*(bv - x), 0))))
def dphi(f, x, h=1e-6):
    return (f(x + h) - f(x - h))/(2*h)
dv = av + bv
for name, f in [('single', phi1), ('same', lambda x: phi1(x) + phi1(x + dv)), ('opp', lambda x: phi1(x) - phi1(x + dv))]:
    # rings at positions; magnet (lower) centre at Z=0; relative coordinate of ring = Z - zr ; use many offsets to average
    Fs = []
    for off in np.linspace(0, 1/nv, 7, endpoint=False):
        zr = np.arange(-40, 40, 1/nv) + off
        x = 0 - zr
        # magnet moving down: dZ/dt=-v ; EMF = -dPhi/dt = v*Phi'(x) ; current I = EMF/R
        I = vv*dphi(f, x)/Rv
        # power dissipated = sum I^2 R ; braking force = P/v
        Fs.append(np.sum(I**2*Rv)/vv)
    print(name, 'braking force sim', np.mean(Fs), ' formula n v J/R', nv*vv*{'single': 2*kv**2*(bv-av), 'same': 2*kv**2*(bv-av), 'opp': 6*kv**2*(bv-av)}[name]/Rv)

# Ring current sequence for opposite orientation: magnet lower centre Z from +big to -big
Zs = np.linspace(8, -12, 2001)
f = lambda x: phi1(x) - phi1(x + dv)
I = vv*dphi(f, Zs)/Rv
unit = vv*kv/Rv
vals_seen = []
for val in np.round(I/unit, 3):
    if not vals_seen or vals_seen[-1] != val:
        vals_seen.append(val)
print('opposite current sequence (units vk/R):', vals_seen)
f2 = lambda x: phi1(x) + phi1(x + dv)
I2s = np.round(vv*dphi(f2, Zs)/Rv/unit, 3)
seq = []
for val in I2s:
    if not seq or seq[-1] != val:
        seq.append(val)
print('same current sequence:', seq)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*(abs(float(b)) or 1)
# Φ(z) の傾き：(-b,-a) で +k、(a,b) で -k。もう1個の磁石は D だけ上（sg=-1 は逆向き）
def _segs(q,D=None,sg=1):
    A_,B_=q[a],q[b]; s_=[(-B_,-A_,1),(A_,B_,-1)]
    if D is not None: s_+=[(lo-D,hi-D,sg*c) for lo,hi,c in s_]
    p_=[]
    for y in sorted(y for s in s_ for y in s[:2]):
        if not p_ or y-p_[-1]>1e-9: p_.append(y)
    return [(sum(c for lo,hi,c in s_ if lo<(p0+p1)/2<hi)*q[Phi0]/(B_-A_),p1-p0) for p0,p1 in zip(p_[:-1],p_[1:])]
_J=lambda q,D=None,sg=1: sum(c*c*h for c,h in _segs(q,D,sg))
_heat=lambda q: q[v]*_J(q)/q[R]                            # ∫(vΦ')²/R dt、dt=dz/v
_vt=lambda q,N_=1,D=None,sg=1: N_*q[M]*q[g]*q[R]/(q[n]*_J(q,D,sg))      # 重力の仕事率 N_ M g v = n v² J/R
_rt=lambda D,sg: (lambda q: q['v_1']*_vt(q,2,D(q),sg)/_vt(q))          # v_1 を単位にした値
_vals=[{a:.31,b:.84,Phi0:1.7,v:.62,n:7.3,R:2.1,M:.45,g:9.8,'v_1':1.37}, {a:1.2,b:1.9,Phi0:.38,v:2.4,n:3.1,R:.57,M:1.6,g:9.8,'v_1':.29}]
_d=lambda q: q[a]+q[b]; _far=lambda q: 2.3*q[b]
check(__file__, [('1','起電力の大きさ',lambda q: q[v]*max(abs(c) for c,_ in _segs(q))), ('1','1つのリングのジュール熱',_heat), ('1','単位時間のジュール熱',lambda q: q[n]*q[v]*_heat(q)), ('1','v_1',_vt),
                 ('2','v_甲',_rt(_d,1)), ('3','v_乙',_rt(_d,-1)), ('5','組甲',_rt(_far,1)), ('5','組乙',_rt(_far,-1))], vals=_vals)
# (4) 文中の電流と時間：磁石が下がると z は減るので、区間を上から順に見る（I = vΦ'/R）
for _q in _vals:
    _I1=_q[Phi0]*_q[v]/(_q[R]*(_q[b]-_q[a])); _s,_f=(_q[b]-_q[a])/_q[v],2*_q[a]/_q[v]
    _got=[(_q[v]*c/_q[R],h/_q[v]) for c,h in _segs(_q,_d(_q),-1)[::-1]]; _want=[(-_I1,_s),(0,_f),(2*_I1,_s),(0,_f),(-_I1,_s)]
    assert len(_got)==5 and all(_ok(i,j) and _ok(h,k_) for (i,h),(j,k_) in zip(_got,_want))
    assert _ok(_J(_q,2*_q[b],-1),2*_J(_q))                 # (5) ちょうど d=2b でも成り立つ
# リングを1個ずつ並べた数値計算の制動力（折れ目の上のリングの分だけ粗い）
_q={a:av,b:bv,Phi0:P0v}
for _F,_D,_sg in ((phi1,None,1),(lambda x: phi1(x)+phi1(x+dv),dv,1),(lambda x: phi1(x)-phi1(x+dv),dv,-1)):
    _zr=np.arange(-40,40,1/nv)+.3/nv
    assert _ok(np.sum((vv*dphi(_F,_zr)/Rv)**2*Rv)/vv,nv*vv*_J(_q,_D,_sg)/Rv,5e-3)

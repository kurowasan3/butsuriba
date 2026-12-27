import sympy as sp, numpy as np
m,g,R,v,L,th=sp.symbols('m g R v L theta',positive=True)
r=sp.Matrix([R*sp.cos(th),R*sp.sin(th)])
vel=sp.diff(r,th)*v/R          # counterclockwise, speed v
acc=sp.diff(vel,th)*v/R
T=sp.simplify(m*acc-m*sp.Matrix([0,-g]))
print('T vec',T.T)
print('|T|^2',sp.simplify(T.dot(T)))
P=sp.simplify(T.dot(vel)); print('power',P)
for t0 in [sp.pi/2,3*sp.pi/2,0]:
    Tv=T.subs(th,t0); n=sp.sqrt(Tv.dot(Tv))
    print(t0,'T=',sp.simplify(Tv.T),'hand=',sp.simplify((r.subs(th,t0)+L*Tv/n).T))
# numeric check: v^2<gR at top => hand above
vals={m:1,g:9.8,R:0.5,v:1.5,L:0.5}
Tv=T.subs(th,sp.pi/2).subs(vals); print('slow case top T',Tv.T)
print('cycle work',sp.integrate(P/v*R,(th,0,2*sp.pi)))

# 登録した答えとの照合
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
_fast=[{m:.7,g:9.8,R:.43,v:3.1,L:1.27,th:.6}, {m:1.9,g:9.8,R:.8,v:4.6,L:.35,th:2.3}]      # v^2>gR
_slow=[{m:.7,g:9.8,R:.43,v:1.3,L:1.27,th:.6}, {m:1.9,g:9.8,R:.8,v:2.2,L:.35,th:2.3}]      # v^2<gR
assert all(_s[v]**2>_s[g]*_s[R] for _s in _fast) and all(_s[v]**2<_s[g]*_s[R] for _s in _slow)
_Tm=lambda t0: sp.sqrt(T.dot(T)).subs(th,t0)                 # 張力の大きさ
_hd=lambda t0,i: (r+L*T/sp.sqrt(T.dot(T)))[i].subs(th,t0)    # 手の位置＝小球＋糸の長さ×張力の向き
_b,_t,_rt=3*sp.pi/2,sp.pi/2,sp.sqrt(v**4+g**2*R**2)
_tex=[('1 x',_hd(_b,0),0,_fast+_slow), ('1 y',_hd(_b,1),L-R,_fast+_slow), ('1 T',_Tm(_b),m*(v**2/R+g),_fast+_slow),
      ('2 速い x',_hd(_t,0),0,_fast), ('2 速い y',_hd(_t,1),R-L,_fast), ('2 速い T',_Tm(_t),m*(v**2/R-g),_fast),
      ('2 遅い x',_hd(_t,0),0,_slow), ('2 遅い y',_hd(_t,1),R+L,_slow), ('2 遅い T',_Tm(_t),m*(g-v**2/R),_slow),
      ('3 x',_hd(0,0),R-L*v**2/_rt,_fast+_slow), ('3 y',_hd(0,1),L*g*R/_rt,_fast+_slow),
      ('4 P',P,m*g*v*sp.cos(th),_fast+_slow), ('4 最大',P.subs(th,0),m*g*v,_fast+_slow), ('4 総和',sp.integrate(P*R/v,(th,0,2*sp.pi)),0,_fast+_slow)]
for _n,_c,_f,_vs in _tex:                # 名前、計算、答え、値の組
    for _s in _vs: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _fast+_slow:                   # 仕事率は θ=0 で最大
    _P=[float(P.subs({**_s,th:_a})) for _a in np.linspace(-np.pi,np.pi,201)]; assert np.argmax(_P)==100
print('PHY-OSC-043：答えの式',len(_tex),'個と一致')

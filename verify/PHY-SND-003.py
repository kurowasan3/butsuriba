# M69-1: S passes O at t=0 moving toward fixed reflector R (distance D), emits f0 during [0,T]
import sympy as sp, numpy as np
V,v,T,D,f0,te=sp.symbols('V v T D f0 t_e',positive=True)
# arrival time at O (x=0) of the wave emitted at te (S at x=v te)
ta_dir=te+v*te/V
ta_ref=te+(D-v*te)/V+D/V
t1=sp.simplify(ta_dir.subs(te,T)-ta_dir.subs(te,0)); t2=sp.simplify(ta_ref.subs(te,T)-ta_ref.subs(te,0))
print("t1",t1,"  t2",t2)
# frequencies = f0 / (d ta/d te)
fd=sp.simplify(f0/sp.diff(ta_dir,te)); fr=sp.simplify(f0/sp.diff(ta_ref,te))
print("f_dir",fd,"  f_ref",fr)
start_ref=ta_ref.subs(te,0); end_dir=ta_dir.subs(te,T); end_ref=ta_ref.subs(te,T)
print("end_ref-end_dir",sp.simplify(end_ref-end_dir))
overlap=sp.simplify(end_dir-start_ref); print("overlap",overlap)
N=sp.simplify((fr-fd)*overlap); print("beats N",sp.factor(N))
# alt: wave counting -> number of reflected waves arriving in [start_ref,end_dir] minus direct waves in same interval
te_ref_end=sp.solve(sp.Eq(ta_ref,end_dir),te)[0]
te_dir_start=sp.solve(sp.Eq(ta_dir,start_ref),te)[0]
Nref=f0*te_ref_end; Ndir=f0*(T-te_dir_start)
print("wave-count check:",sp.simplify(Nref-Ndir-N))
# numeric sanity
vals={V:340,v:3.4,T:2.0,D:300,f0:600}
print({k:float(e.subs(vals)) for k,e in [('t1',t1),('t2',t2),('overlap',overlap),('N',N)]})

# 登録した答えとの照合（採点欄が無いので、答えの式・数値を表にして比べる）。波の山を追い、出た時刻から O に届く時刻を出す
def _track(V,v,D,te):                          # 出た時刻 te → (直接音, 反射音) が O(x=0) に届く時刻
    x=v*te; return te+x/V, te+(D-x)/V+D/V      # S から O へ／S から R へ、R から O へ
def _run(V,v,T,D,f0):
    te=np.linspace(0,T,2001); d,r=_track(V,v,D,te)             # 出し始めから出し終わりまで
    d1,r1=_track(V,v,D,np.array([.2*T,.2*T+1/f0]))             # 続いて出た2つの山
    lo,hi=max(d[0],r[0]),min(d[-1],r[-1])                      # 両方が聞こえる時間帯（lo<hi のとき）
    ph=lambda arr,t: f0*np.interp(t,arr,te)                    # 時刻 t までに届いた波の数
    n=(ph(r,hi)-ph(r,lo))-(ph(d,hi)-ph(d,lo))                  # 届いた波の数の差＝うなりの回数
    return dict(t1=d[-1]-d[0],t2=r[-1]-r[0],f1=1/np.diff(d1)[0],f2=1/np.diff(r1)[0],start=r[0],end=r[-1],lap=hi-lo,N=n,ph=ph,d=d,r=r,lo=lo,hi=hi)
_tex=[]
for _V,_v,_T,_D,_f in [(2.9,.71,1.7,2.05,5.3),(1.6,.37,2.3,1.31,7.9)]:   # どちらも (3) の条件を満たす
    _c=_run(_V,_v,_T,_D,_f); assert _c['lap']>0 and _c['end']>_c['d'][-1]
    _g=np.linspace(_v*_T,3*_V*_T,4001)[1:]; _on=np.array([_run(_V,_v,_T,x,_f)['lap']>0 for x in _g])   # (3) D を vT から走査
    assert _on[0] and np.all(np.diff(_on.astype(int))<=0)      # 条件を満たす D は、vT のすぐ上から1つながり
    _tex+=[('1 t1',_c['t1'],(_V+_v)/_V*_T,1e-9),('1 t2',_c['t2'],(_V-_v)/_V*_T,1e-9),
           ('2 f1',_c['f1'],_V/(_V+_v)*_f,1e-9),('2 f2',_c['f2'],_V/(_V-_v)*_f,1e-9),
           ('3 聞き始め',_c['start'],2*_D/_V,1e-9),('3 聞き終わり',_c['end'],_T+(2*_D-_v*_T)/_V,1e-9),
           ('3 下限',_g[_on][0],_v*_T,2e-2),('3 上限',_g[_on][-1],(_V+_v)*_T/2,3e-3),
           ('4 N',_c['N'],2*_v*_f*((_V+_v)*_T-2*_D)/(_V**2-_v**2),1e-9)]
_c=_run(340.,10.,2.0,300.,462.)                # (5) の数値
_t=np.linspace(_c['lo'],_c['hi'],200001); _env=abs(np.exp(2j*np.pi*_c['ph'](_c['d'],_t))+np.exp(2j*np.pi*_c['ph'](_c['r'],_t)))
_min=int(np.sum((_env[1:-1]<_env[:-2])&(_env[1:-1]<=_env[2:])))          # 2つの波の和の振幅が極小（音が弱まる）になる回数
_tex+=[('5 N',float(f"{_c['N']:.1e}"),8.0,1e-9),('5 和の波から数えた回数',_min,8.0,1e-9)]
for _n,_p,_q,_e in _tex: assert abs(_p-_q)<=_e*abs(_q),(_n,_p,_q)         # 名前、計算、答え、ずれの範囲
print('PHY-SND-003：答えの式・数値',len(_tex),'個と一致。(5) 丸める前 N =',_c['N'],' 重なり',_c['lap'],'s')

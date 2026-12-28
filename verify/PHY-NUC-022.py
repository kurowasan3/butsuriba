# S0604-1 hydrogen-like ion series overlap, counting, identification
import sympy as sp, math
m,n=sp.symbols('m n',positive=True)
# (1) overlap condition: longest wl of series m+1 is inf? No: series m+1 occupies 1/lam in (Z^2R(1/(m+1)^2-1/(m+2)^2), Z^2R/(m+1)^2]
# series m occupies 1/lam in [Z^2R(1/m^2-1/(m+1)^2), Z^2R/m^2). Overlap iff 1/(m+1)^2 > 1/m^2-1/(m+1)^2
for M in range(1,8):
    ov = 1/(M+1)**2 > 1/M**2-1/(M+1)**2
    print(M, ov)
print(sp.solve(sp.Eq(2*m**2,(m+1)**2),m))
# (2) count lines of series m with wavelength longer than limit of series m+1
def count(M):
    return [N for N in range(M+1,200) if 1/M**2-1/N**2 < 1/(M+1)**2]
for M in [3,4,5,6]:
    c=count(M); print(M,c,len(c), M*(M+1)/math.sqrt(2*M+1))
# (3) data
l1=91.18 # nm, hydrogen Lyman limit hc/13.6eV
hc=1239.84; print("hc/13.6=",hc/13.6)
lim1=hc/13.6
lp,lq=51.3,91.2
print("ratio",lq/lp, 16/9)
Z2=9*lim1/lp; print("Z^2 (m=3)",Z2)
Z2b=36*lim1/lp; print("Z^2 if (6,8)",Z2b, " series7 limit",49*lim1/64)
# all series limits for Z=4
for M in range(1,7): print("limit",M, M*M*lim1/16)
# (4) identify line 80.1 nm
Z=4
for M in range(1,6):
    for N in range(M+1,40):
        lam=1/(Z*Z/lim1*(1/M**2-1/N**2))
        if abs(lam-80.1)<1.0: print("match",M,N,lam)
# ionization energy from n=2 of Z=4
print("E_ion(n=2)",16*13.6/4)
print("==== final version uses Z=6, limits 40.5 & 63.3 nm, line 72.9 nm")
lp,lq=40.5,63.3
print("ratio",lq/lp,25/16)
print("Z^2 (m=4)",16*lim1/lp,"Z^2 if (8,10)",64*lim1/lp,"series9 limit if Z=12",81*lim1/144)
Z=6
for M in range(1,8): print("limit",M, M*M*lim1/Z**2)
for M in range(1,9):
    for N in range(M+1,400):
        lam=1/(Z*Z/lim1*(1/M**2-1/N**2))
        if abs(lam-72.9)<0.3: print("match",M,N,lam)
# n continuous for series 5 at 72.9
x=0.04-lim1/(36*72.9); print("series5 needs 1/n^2=",x,"n=",1/math.sqrt(x))
print("series4 lines:",[round(1/(Z*Z/lim1*(1/16-1/N**2)),2) for N in range(5,9)])
for M in range(1,9):
    for N in range(M+1,400):
        lam=1/(Z*Z/lim1*(1/M**2-1/N**2))
        if abs(lam-52.1)<0.3: print("match52",M,N,lam)

# 登録した答えとの照合（採点欄が無いので、答えの tex の式・数値を表にして比べる）。λ0 は問題文の 91.2 nm を使う
from fractions import Fraction as _F
_L,_Zs,_ms,_ns=sp.symbols('lambda_0 Z m n',positive=True)
_lam=_L/(-_Zs**2/_ns**2+_Zs**2/_ms**2)                       # hc/λ = E_n-E_m、λ0 = hc/E0
_lim=sp.limit(_lam,_ns,sp.oo)                                # 系列の短波長の極限
_w=lambda Zv,M,N_: _F(912,10)/(Zv*Zv)/(_F(1,M*M)-_F(1,N_*N_)); _wl=lambda Zv,M: _F(912,10)*M*M/(Zv*Zv)      # 分数で正確に
for _Z in (1,2,6,11):                    # 範囲：λ は n とともに単調に減り、極限には届かない
    for M in range(1,30):
        _q=[_w(_Z,M,N_) for N_ in range(M+1,M+200)]; assert max(_q)==_q[0] and all(a>b for a,b in zip(_q,_q[1:])) and _q[-1]>_wl(_Z,M)
        assert (_q[0]>_wl(_Z,M+1))==(M>=3)                   # 重なる条件（Z によらない）
        _in=[N_ for N_ in range(M+1,M+3000) if _w(_Z,M,N_)>_wl(_Z,M+1)]                  # 系列 m+1 に入り込む線を総当たり
        assert _in==[N_ for N_ in range(M+1,M+3000) if N_*N_*(2*M+1)<(M*(M+1))**2]
_i6=[N_ for N_ in range(7,3000) if _w(1,6,N_)>_wl(1,7)]
_nc=sp.solve(sp.Eq(_lam,_lim.subs(_ms,_ms+1)),_ns)[0]        # 境目の n
_mc=[q for q in sp.solve(sp.Eq(_lam.subs(_ns,_ms+1),_lim.subs(_ms,_ms+1)),_ms) if q.is_positive]
assert len(_mc)==1
_fit=[]; _ratio=[]
for _Z in range(1,61):                   # (3) Z と系列の組を総当たり。P, Q と 0.1 nm 以内で合うもの
    _l=[M for M in range(1,600) if 35<=_wl(_Z,M)<=80]
    _p=[M for M in _l if abs(_wl(_Z,M)-_F(405,10))<_F(1,10)]; _q=[M for M in _l if abs(_wl(_Z,M)-_F(633,10))<_F(1,10)]
    if _p and _q: _ratio.append((_Z,_p[0],_q[0]))
    if _p and _q and len(_l)==2: _fit.append((_Z,_p[0],_q[0]))                          # 範囲内の密集がこの2つだけ
assert len(_fit)==1 and len(_ratio)>1 and (12,8,10) in _ratio, (_fit,_ratio)
_id=lambda w0: [(N_,M) for M in range(1,60) for N_ in range(M+1,3000) if abs(_w(_fit[0][0],M,N_)-w0)<_F(1,10)]       # (4) すべての遷移から探す
_s1,_s2=_id(_F(729,10)),_id(_F(521,10)); assert len(_s1)==len(_s2)==1, (_s1,_s2)
_tex=[('1 下限',_lim,_ms**2*_L/_Zs**2), ('1 上限',_lam.subs(_ns,_ms+1),_ms**2*(_ms+1)**2/(2*_ms+1)*_L/_Zs**2), ('1 m の境目',_mc[0],1+sp.sqrt(2)), ('1 最小の m',min(M for M in range(1,30) if _w(1,M,M+1)>_wl(1,M+1)),3),
      ('2 n の上限',_nc,_ms*(_ms+1)/sp.sqrt(2*_ms+1)), ('2 n の最小',_i6[0],7), ('2 n の最大',_i6[-1],11), ('2 本数',len(_i6),5),
      ('3 Z',_fit[0][0],6), ('3 P',_fit[0][1],4), ('3 Q',_fit[0][2],5), ('4 * n',_s1[0][0],6), ('4 * m',_s1[0][1],4), ('4 ** n',_s2[0][0],4), ('4 ** m',_s2[0][1],3)]
for _n,_c,_f in _tex:                    # 名前、計算、答え
    for _s in ({_L:1.7,_Zs:2.3,_ms:3.6},{_L:.6,_Zs:5.2,_ms:7.1}):
        _x,_y=float(sp.sympify(_c).subs(_s)),float(sp.sympify(_f).subs(_s)); assert abs(_x-_y)<=1e-9*abs(_y), (_n,_x,_y)
print('PHY-NUC-022：答えの式・数値',len(_tex),'個と一致','比と Z だけで合う組',_ratio,'λ(6→4)',float(_w(6,4,6)),'λ(4→3)',float(_w(6,3,4)))

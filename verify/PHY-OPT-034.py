# O20253-1 verification: wedge / parallel films with phase-shift arrangements
import sympy as sp, numpy as np
lam0,L,D,n,F0=sp.symbols('lambda0 L D n F0',positive=True)
# (1) air: one pi shift -> dark condition 2t = m lam ; t = D x/L ; spacing
dx_air = lam0*L/(2*D)
# (2) liquid n (n1<n<n2): both pi -> bright 2 n t = m lam, spacing
Dp=sp.symbols('Dp',positive=True)
dx_liq = lam0*L/(2*n*Dp)
sol=sp.solve(sp.Eq(dx_liq,dx_air),Dp)[0]; print('D\'=',sol)
k=sp.simplify(F0/(D-sol)); print('k=',k)
# II numeric scan
lmin,lmax=400e-9,760e-9
def reinforced(d,mode,nl=1.60):
    out=[]
    for m in range(0,40):
        if mode=='liq':
            if m==0: continue
            lam=2*nl*d/m
        else:
            lam=4*d/(2*m+1)
        if lmin<=lam<=lmax: out.append(lam)
    return out
print('F=0 liquid:',[round(x*1e9,1) for x in reinforced(400e-9,'liq')])
def windows(mode):
    ds=np.linspace(1e-10,400e-9,400001); empty=[len(reinforced(d,mode))==0 for d in ds]
    res=[];start=None
    for d,e in zip(ds,empty):
        if e and start is None: start=d
        if (not e) and start is not None: res.append((start,d)); start=None
    if start is not None: res.append((start,ds[-1]))
    return [(round(a*1e9,2),round(b*1e9,2)) for a,b in res]
print('liquid windows nm:',windows('liq'))
print('air windows nm:',windows('air'))
# general ratio condition: liquid consecutive ratio (m+1)/m max 2 ; air (2m+3)/(2m+1) max 3
r=sp.symbols('r',positive=True)
print('liquid window between m=1,2 exists iff 2>r ; air iff 3>r ; r here=',lmax/lmin)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_sig=lambda z,k: float(f'{float(z):.{k-1}e}')                # 有効数字 k 桁（答えの桁）に丸めてから比べる
def _cmp(tab):                                               # 名前、計算、答え、値の組、（許容誤差）
    for nm,c,w,vs,*tl in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_),*tl), nm
from fractions import Fraction as _Fr
_rf=lambda na,nb: 1 if na<nb else 0                          # 反射の位相のずれ（π 単位）
_n1,_n2=1.5,1.7; _ph=lambda ng: abs(_rf(_n1,ng)-_rf(ng,_n2))   # 上面と下面での反射の位相の差（π 単位）
_pA,_pL=_ph(1.),_ph(1.6); assert np.cos(np.pi*_pA)<0<np.cos(np.pi*_pL)      # O（厚さ 0）：空気は暗い、液体は明るい
_xx,_mm,_ts=sp.symbols('x m t_s',positive=True)
def _dx(nn,ph,h):                                            # 右端の厚さ h：2nt/λ+ph/2 = m の x と、m+1 の x の差
    X_=lambda q: sp.solve(sp.Eq(2*nn*h*_xx/L/lam0+sp.Rational(ph,2),q),_xx)[0]; return sp.simplify(X_(_mm+1)-X_(_mm))
_dA,_dL=_dx(1,_pA,D),_dx(n,_pL,D)
_h=sp.solve(sp.Eq(_dx(n,_pL,_ts),_dA),_ts)[0]; _k=sp.simplify(F0/(D-_h))
_a,_b=400e-9,760e-9
def _cnt(ds,nn,ph,a_=_a,b_=_b): return np.floor(2*nn*ds/a_+ph/2)-np.ceil(2*nn*ds/b_+ph/2)+1      # 2nd/λ+ph/2 が整数になる可視光の数
_l4=sorted([2*1.6*4e-7/(j-_pL/2) for j in range(1,60) if _a<=2*1.6*4e-7/(j-_pL/2)<=_b],reverse=True); assert len(_l4)==2==_cnt(np.array([4e-7]),1.6,_pL)[0]
check(__file__, [('1','Δx_0',lambda s: _dA.subs(s)), ('3','k',_k), ('4','波長（長い順に1つ目）',_sig(_l4[0],3)), ('4','波長（2つ目）',_sig(_l4[1],3))],
      vals=[{lam0:.63,L:3.1,D:.17,n:1.37,F0:2.3,'Δ':1.,'x_0':1.}, {lam0:.48,L:1.9,D:.29,n:1.61,F0:.7,'Δ':1.,'x_0':1.}])
def _gap(ds,nn,ph,*ab):                                      # 強め合う可視光が 1 つもない d の区間（総当たり）
    z=np.concatenate([[0],(_cnt(ds,nn,ph,*ab)<=0).astype(int),[0]]); e=np.diff(z); return [(ds[i],ds[j-1]) for i,j in zip(np.where(e==1)[0],np.where(e==-1)[0])]
_ds=np.arange(1,800001)*.5e-12; _gL,_gA=_gap(_ds,1.6,_pL),_gap(_ds,1.,_pA); assert len(_gL)==len(_gA)==2
_Fk=lambda q: 2*(4e-7-q)                                     # F/k：2個のスペーサーが F/2 ずつ受けて (F/2)/k 縮む
def _thr(ph):                                                # (7) 途中の区間が現れる r の境目を二分法で
    lo,hi=1.2,6.
    for _ in range(24):
        r_=(lo+hi)/2; q=np.arange(1,40001)*2.5e-4+1.3e-7; lo,hi=(r_,hi) if len(_gap(q,.5,ph,1.,r_))>1 else (lo,r_)
    return lo
_vs=[{lam0:.63,L:3.1,D:.17,n:1.37}, {lam0:.48,L:1.9,D:.29,n:1.61}]
_tex=[('2 間隔',_dL,lam0*L/(2*n*D),_vs), ('5 d 中 下',_gL[1][0],2.375e-7,[{}],1e-5), ('5 d 中 上',_gL[1][1],2.50e-7,[{}],1e-5), ('5 d 端',_gL[0][1],1.25e-7,[{}],1e-5),
      ('5 F 中 下',_Fk(_gL[1][1]),3.00e-7,[{}],1e-5), ('5 F 中 上',_Fk(_gL[1][0]),3.25e-7,[{}],1e-5), ('5 F 端',_Fk(_gL[0][1]),5.50e-7,[{}],1e-5), ('5 F 端 上',_Fk(0),8.00e-7,[{}]),
      ('6 d 中 下',_gA[1][0],1.90e-7,[{}],1e-5), ('6 d 中 上',_gA[1][1],3.00e-7,[{}],1e-5), ('6 d 端',_gA[0][1],1.00e-7,[{}],2e-5),
      ('7 液体',_thr(_pL),2,[{}],1e-3), ('7 空気',_thr(_pA),3,[{}],1e-3)]
_cmp(_tex)
assert _gL[0][0]==_gA[0][0]==_ds[0]                          # 薄い側の区間は d=0 まで続く

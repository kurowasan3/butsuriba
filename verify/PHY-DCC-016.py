# Q159-1 無限格子の隣接点間の合成抵抗（重ね合わせ）を大きな有限格子の数値計算で確認
import numpy as np, scipy.sparse as sps, scipy.sparse.linalg as spl
def R_between(edges,N,a,b):
    i,j=np.array(edges).T
    L=sps.coo_matrix((np.ones(len(i)),(i,j)),shape=(N,N)); L=L+L.T
    deg=np.array(L.sum(1)).ravel(); Lap=(sps.diags(deg)-L).tocsr()
    # ground node 0 (far corner)
    keep=np.arange(1,N); A=Lap[keep][:,keep]
    rhs=np.zeros(N); rhs[a]=1; rhs[b]=-1
    v=spl.spsolve(A.tocsc(),rhs[keep]); V=np.zeros(N); V[keep]=v
    return V[a]-V[b], V
def square(n):
    idx=lambda x,y:x*n+y; E=[]
    for x in range(n):
        for y in range(n):
            if x+1<n:E.append((idx(x,y),idx(x+1,y)))
            if y+1<n:E.append((idx(x,y),idx(x,y+1)))
    return E,n*n,idx(n//2,n//2),idx(n//2+1,n//2)
def triangular(n):
    idx=lambda x,y:x*n+y; E=[]
    for x in range(n):
        for y in range(n):
            if x+1<n:E.append((idx(x,y),idx(x+1,y)))
            if y+1<n:E.append((idx(x,y),idx(x,y+1)))
            if x+1<n and y+1<n:E.append((idx(x,y),idx(x+1,y+1)))
    return E,n*n,idx(n//2,n//2),idx(n//2+1,n//2)
def honeycomb(n):
    # brick-wall representation: square lattice with every other vertical bond removed
    idx=lambda x,y:x*n+y; E=[]
    for x in range(n):
        for y in range(n):
            if x+1<n:E.append((idx(x,y),idx(x+1,y)))
            if y+1<n and (x+y)%2==0:E.append((idx(x,y),idx(x,y+1)))
    return E,n*n,idx(n//2,n//2),idx(n//2+1,n//2)
def cubic(n):
    idx=lambda x,y,z:(x*n+y)*n+z; E=[]
    for x in range(n):
        for y in range(n):
            for z in range(n):
                if x+1<n:E.append((idx(x,y,z),idx(x+1,y,z)))
                if y+1<n:E.append((idx(x,y,z),idx(x,y+1,z)))
                if z+1<n:E.append((idx(x,y,z),idx(x,y,z+1)))
    c=n//2; return E,n**3,idx(c,c,c),idx(c+1,c,c)
for name,f,n,exact in [('square',square,301,1/2),('triangular',triangular,301,1/3),('honeycomb',honeycomb,301,2/3),('cubic',cubic,21,1/3)]:
    E,N,a,b=f(n); r,V=R_between(E,N,a,b)
    print(f'{name:10s} R_AB/R = {r:.5f}  (expected {exact:.5f})')
# power fraction in edge AB (square): current in AB = (V_a-V_b)/R
E,N,a,b=square(301); r,V=R_between(E,N,a,b)
print('square: current in AB =',V[a]-V[b],' power fraction AB =',(V[a]-V[b])**2/r)
# capacitor lattice: same math with admittance; energy fraction = (1/2)C V^2 / ((1/2)(2C) V^2) = 1/2

# 登録した答えとの照合（採点欄が無いので、答えの式を表にして比べる）。大きな有限の格子で節点の電流の和の式を解く
def _solve(E,N,fix,inj):                                    # fix：電位を決めた点、inj：流し込む電流（どちらも 点→値、抵抗 1）
    i,j=np.array(E).T; W=sps.coo_matrix((np.ones(len(i)),(i,j)),shape=(N,N)); W=W+W.T
    L=(sps.diags(np.array(W.sum(1)).ravel())-W).tocsr(); u=np.zeros(N); q=np.zeros(N)
    for k,w in fix.items(): u[k]=w
    for k,w in inj.items(): q[k]=w
    fr=np.ones(N,bool); fr[list(fix)]=False; fr=np.nonzero(fr)[0]
    u[fr]=spl.spsolve(L[fr][:,fr].tocsc(),(q-L@u)[fr]); return u,L@u,(u[i]-u[j])**2    # 電位、各点へ外から入る電流、各辺の電力
_n=161; _R,_I,_C,_V=1.7,.83,.37,2.9; _tex=[]; _T=1e-3       # 有限の大きさによるずれは 1e-3 より小さい
_edge={k:0. for k in range(_n*_n) if k//_n in (0,_n-1) or k%_n in (0,_n-1)}            # まわりの縁を電位 0 にして遠方とみなす
for _name,_f,_ans in (('正方',square,_R/2),('蜂の巣',honeycomb,2*_R/3),('三角',triangular,_R/3)):
    _E,_N,_a,_b=_f(_n); _z=sum(_a in e for e in _E); assert (_a,_b) in _E or (_b,_a) in _E
    _nb=[p+q-_a for p,q in _E if _a in (p,q)]; assert _z==sum(_b in e for e in _E)
    _ua,_,_=_solve(_E,_N,_edge,{_a:_I}); _ub,_,_=_solve(_E,_N,_edge,{_b:-_I}); _u,_q,_p=_solve(_E,_N,_edge,{_a:_I,_b:-_I})
    assert all(abs((_ua[_a]-_ua[k])/(_I/_z)-1)<_T for k in _nb)                         # A から z 本に等しく分かれる
    assert np.abs(_u-_ua-_ub).max()<1e-9 and abs(sum(_q[k] for k in _edge))<1e-9        # 重ね合わせ、遠方との出入りの和は 0
    _Rab=_R*(_u[_a]-_u[_b])/_I; assert abs(_p.sum()/(_I*(_u[_a]-_u[_b]))-1)<1e-9         # 電池の供給＝消費の和
    _tex+=[('3 '+_name,_Rab,_ans,_T),('3 2R/z '+_name,_Rab,2*_R/_z,_T)]
    if _z==4:                                               # 電流は A→B を正とする
        _tex+=[('1 流し込み',_ua[_a]-_ua[_b],_I/4,_T),('1 取り出し',_ub[_a]-_ub[_b],_I/4,_T),
               ('1 V_AB',_R*(_u[_a]-_u[_b]),_R*_I/2,_T),('1 R_AB',_Rab,_R/2,_T),('2 電力の割合',(_u[_a]-_u[_b])**2/_p.sum(),1/2,_T)]
        # (4) コンデンサー：A を V、B を 0 にし、ほかの点の電気量の和は 0（縁も孤立させる）
        _w,_Q,_U=_solve(_E,_N,{_a:_V,_b:0.},{}); assert abs(_Q[_a]+_Q[_b])<1e-9
        _tex+=[('4 電気量',_C*_Q[_a],2*_C*_V,_T),('4 エネルギーの割合',(_w[_a]-_w[_b])**2/_U.sum(),1/2,_T)]
        assert abs(_C*_U.sum()/2/(_C*_Q[_a]*_V/2)-1)<1e-9   # 各コンデンサーのエネルギーの和＝QV/2
for _m,_c,_x,_t in _tex: assert abs(_c/_x-1)<_t, (_m,_c,_x)  # 名前、計算、答え、ずれの範囲
print('PHY-DCC-016：答えの式',len(_tex),'個と一致（最大のずれ',f'{max(abs(c/x-1) for _,c,x,_ in _tex):.1e}）')

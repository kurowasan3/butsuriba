# Q162-1 半無限導体の4探針法と側面による鏡像
import sympy as sp, numpy as np, scipy.sparse as sps, scipy.sparse.linalg as spl
a,b,rho,I=sp.symbols('a b rho I',positive=True)
c=rho*I/(2*sp.pi)
def Vpt(x,y):  # potential at surface point (x,y) ; source at (0,b0) sink at (3a,b0) with face at y=0, electrodes at y=b
    pass
# electrodes on line y=b, face at y=0 -> images at y=-b
src=[(0,b,1),(0,-b,1),(3*a,b,-1),(3*a,-b,-1)]
def V(x,y,imgs=True):
    s=0
    for (X,Y,q) in (src if imgs else src[0::2]):
        s+=q/sp.sqrt((x-X)**2+(y-Y)**2)
    return c*s
V23=sp.simplify(V(a,b)-V(2*a,b)); V23n=sp.simplify(V(a,b,False)-V(2*a,b,False))
print('no face: V23 =',V23n,' -> rho =',sp.solve(sp.Eq(V23n,sp.Symbol('V')),rho))
ratio=sp.simplify(V23/V23n); print('ratio =',ratio)
print('b=a:',sp.nsimplify(ratio.subs(b,a)),float(ratio.subs(b,a)),' b->0:',sp.limit(ratio,b,0),' b->oo:',sp.limit(ratio,b,sp.oo))
# normal derivative on face y=0 vanishes (3D potential incl. depth z)
x,y,z=sp.symbols('x y z',real=True)
phi=sum(q/sp.sqrt((x-X)**2+(y-Y)**2+z**2) for (X,Y,q) in src)
print('dphi/dy at y=0:',sp.simplify(sp.diff(phi,y).subs(y,0)))
# lattice simulation (resistor cubic lattice, unit resistors -> rho = 1*h, h=1)
def sim(Nx,Ny,Nz,bb,aa):
    idx=lambda i,j,k:(i*Ny+j)*Nz+k; N=Nx*Ny*Nz
    I_,J_=[],[]
    for i in range(Nx):
        for j in range(Ny):
            for k in range(Nz):
                n=idx(i,j,k)
                if i+1<Nx: I_.append(n);J_.append(idx(i+1,j,k))
                if j+1<Ny: I_.append(n);J_.append(idx(i,j+1,k))
                if k+1<Nz: I_.append(n);J_.append(idx(i,j,k+1))
    I_=np.array(I_);J_=np.array(J_)
    Adj=sps.coo_matrix((np.ones(len(I_)),(I_,J_)),shape=(N,N)); Adj=Adj+Adj.T
    Lp=(sps.diags(np.array(Adj.sum(1)).ravel())-Adj).tocsr()
    x0=(Nx-3*aa)//2
    s=idx(x0,bb,0); t=idx(x0+3*aa,bb,0); p2=idx(x0+aa,bb,0); p3=idx(x0+2*aa,bb,0)
    rhs=np.zeros(N); rhs[s]=1; rhs[t]=-1
    keep=np.arange(1,N)
    v=spl.cg(Lp[keep][:,keep],rhs[keep],rtol=1e-10,maxiter=20000)[0]
    Vv=np.zeros(N); Vv[keep]=v
    return Vv[p2]-Vv[p3]
aa=8
v_face=sim(90,70,45,aa,aa); v_far=sim(90,70,45,35,aa)
th=lambda bb: 1+2*aa/np.sqrt(aa**2+4*bb**2)-aa/np.sqrt(aa**2+bb**2)
print('lattice ratio V(b=a)/V(b=35) =',v_face/v_far,' theory =',th(aa)/th(35))
print('lattice V(b=35)*2*pi*a (should ~1 x th(35) for rho=1):',v_far*2*np.pi*aa, th(35))
# 格子の自由境界は実効的に半格子間隔外側にあるので b_eff = a + 0.5 で比較
print('theory with b_eff=a+0.5:',th(aa+0.5)/th(35.5))

# 登録した答えとの照合（電場の積分で電位を求めて足し合わせる。側面は境界条件と格子の計算で確かめる）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_r,_s,_Vm=sp.symbols('r s V',positive=True)
_ph=sp.integrate(rho*I/(2*sp.pi*_s**2),(_s,_r,sp.oo))       # φ(r)＝∫E dr（E=ρj、無限遠が 0）
_at=lambda P,S: sum(q*_ph.subs(_r,sp.sqrt(sum((p-w)**2 for p,w in zip(P,Q)))) for Q,q in S)     # 電極ごとの電位の和
_re=[((0,b,0),1),((3*a,b,0),-1)]; _im=[((0,-b,0),1),((3*a,-b,0),-1)]                            # 実電極と、側面 y=0 の向こうの電極
_P2,_P3=(a,b,0),(2*a,b,0)
_V=sp.simplify(_at(_P2,_re)-_at(_P3,_re)); _Vd=_at(_P2,_re+_im)-_at(_P3,_re+_im)
_rho=sp.solve(sp.Eq(_V,_Vm),rho)[0]; _ratio=_rho.subs(_Vm,_Vd)/rho
# 解の条件：内部でラプラスの式、側面 y=0 と上面 z=0 で垂直成分 0、P1 のまわりから出る電流が I（これを満たす解は1つ）
_F=_at((x,y,z),_re+_im); _n={a:1.3,b:.7,rho:1.9,I:.83}; _pt={x:.41,y:.52,z:.63}
assert abs(float(sum(sp.diff(_F,w,2) for w in (x,y,z)).subs(_n).subs(_pt)))<1e-12
assert sp.simplify(sp.diff(_F,y).subs(y,0))==0 and sp.simplify(sp.diff(_F,z).subs(z,0))==0
_gr=sp.lambdify((x,y,z),[sp.diff(_F,w).subs(_n) for w in (x,y,z)],'numpy')
_c,_wc=np.polynomial.legendre.leggauss(60); _c=(_c+1)/2; _wc=_wc/2; _az=np.arange(120)*2*np.pi/120                # P1 を囲む半球（z≧0）
_ct,_a2=np.meshgrid(_c,_az,indexing='ij'); _st=np.sqrt(1-_ct**2); _nv=(_st*np.cos(_a2),_st*np.sin(_a2),_ct)
_e=_gr(*(.3*w+o for w,o in zip(_nv,(0,.7,0)))); _j=-sum(p*q for p,q in zip(_e,_nv))/1.9
assert abs((_j*_wc[:,None]).sum()*.3**2*2*np.pi/120/.83-1)<1e-9
# 鏡像を使わない格子の計算（上の sim。境界は節点の半間隔外側）とも、比が 0.5% 以内で合う
_th=lambda bb: float(_ratio.subs({b:bb,a:aa})); assert abs(v_face/v_far/(_th(aa+.5)/_th(35.5))-1)<5e-3
assert abs(sp.limit(_ratio.subs(a,1),b,sp.oo)-1)<1e-12      # 側面が遠ければ (2) に戻る
_ba=float(_ratio.subs(b,a).subs(a,1)); print('b=a の比',_ba)
_sets=[{a:1.3,b:.7,rho:1.9,I:.83,_r:.37,_Vm:2.3},{a:.47,b:1.6,rho:.31,I:2.9,_r:1.9,_Vm:.71}]
check(__file__,[('1','φ(r)',_ph),('2','V',_V),('2','ρ',_rho),('3',"V'",_Vd),('4',"ρ'/ρ",_ratio),
                ('4','b=aのときの比',float(f'{_ba:.2e}')),('4','b→0のときの比',sp.limit(_ratio.subs(a,1),b,0))],vals=_sets)

# 軟鉄の棒つきロボットの地磁気センサー：ベクトルを数値で合成し，ずれの角・楕円・最大値・補正を確かめる
import numpy as np, sympy as sp
from scipy.optimize import minimize_scalar, brentq
B0,ka,ph=sp.symbols('B_0 alpha phi',positive=True)
def field(b0,k,p,rods=1):
    n=np.array([1.0,0.0]); f=np.array([np.cos(p),np.sin(p)]); r=np.array([-np.sin(p),np.cos(p)])  # (北, 東)
    Bv=b0*n+k*(b0*n@f)*f
    if rods==2: Bv=Bv+k*(b0*n@r)*r
    return Bv
vals=[{B0:1.3,ka:0.37,ph:0.6},{B0:0.8,ka:1.4,ph:2.2}]
R={}
for i,s in enumerate(vals):
    Bv=field(s[B0],s[ka],s[ph]); R[i]=dict(B=np.hypot(*Bv),tand=Bv[1]/Bv[0])
    # 補正：どの向きでも東成分が0
    ps=np.linspace(0,2*np.pi,721); B2=np.array([field(s[B0],s[ka],p,2) for p in ps]); assert abs(B2[:,1]).max()<1e-12
    R[i]['mag2']=np.hypot(*B2[0]); assert np.ptp(np.hypot(B2[:,0],B2[:,1]))<1e-12
at=lambda key:(lambda s: R[[i for i in range(2) if vals[i] is s][0]][key])
# (2) κ→0 での δ の最大値/κ
kk=1e-7; res=minimize_scalar(lambda p:-np.arctan2(*field(1,kk,p)[::-1]),bounds=(0,np.pi/2),method='bounded',options={'xatol':1e-10})
assert abs(res.x-np.pi/4)<1e-4; ratio=-res.fun/kk; print('δmax/κ (κ→0) =',ratio)
zeros=[p for p in np.radians([0,90,180,270]) if abs(field(1,0.3,p)[1])<1e-12]; assert len(zeros)==4
# (3) ロボットに固定した座標での先端の軌跡：前方向成分と右向き成分
def ellipse_axes(b0,k):
    ps=np.linspace(0,2*np.pi,3601); pts=[]
    for p in ps:
        Bv=field(b0,k,p); f=np.array([np.cos(p),np.sin(p)]); r=np.array([-np.sin(p),np.cos(p)]); pts.append((Bv@f,Bv@r))
    pts=np.array(pts); return np.abs(pts[:,0]).max(),np.abs(pts[:,1]).max()
b0_=brentq(lambda b: ellipse_axes(b,0.1)[1]-25.0e-6,1e-6,1e-4)   # 短い方の半径は κ によらない
k_=brentq(lambda k: ellipse_axes(b0_,k)[0]-36.0e-6,1e-3,2)
# (4) κ=0.44 の tanδ の最大
res=minimize_scalar(lambda p:-(lambda v:v[1]/v[0])(field(1,k_,p)),bounds=(0,np.pi/2),method='bounded',options={'xatol':1e-12})
tmax=-res.fun; tphi=np.tan(res.x); print(k_,b0_,tmax,tphi)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
check(__file__,[('1','B',at('B')),('1','tanδ',at('tand')),('2','δ_max',ratio*ka),('3','α',k_),('3','B_0',b0_),('4','tanδ_max',tmax),('4','tanφ',tphi),('5','大きさ',at('mag2'))],vals=vals,tol=1e-6)

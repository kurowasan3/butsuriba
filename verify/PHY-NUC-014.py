# P89-1: 静止したポジトロニウムの3光子消滅の運動学
import numpy as np
mc2=511.0
# (2) 正弦定理: E_k ∝ sin φ_ij
phi12,phi23,phi31=np.radians([90,135,135])
w=np.array([np.sin(phi23),np.sin(phi31),np.sin(phi12)]); E=2*mc2*w/w.sum(); print('E1,E2,E3',E, E/mc2)
# 運動量和の確認: 方向 θ1=0, θ2=90°, θ3=90+135=225°
th=np.radians([0,90,225]); p=E[:,None]*np.c_[np.cos(th),np.sin(th)]; print('sum p',p.sum(0))
# (3) 各光子 E<=mc^2 : ランダムな運動学的に許される配置を生成して最大値を確認
rng=np.random.default_rng(1); mx=0
for _ in range(200000):
    a=rng.uniform(0,2*np.pi,3)
    d=np.c_[np.cos(a),np.sin(a)]
    # E1 d1+E2 d2+E3 d3=0 の非負解（E1+E2+E3=2mc2）を求める
    A=np.vstack([d.T,np.ones(3)]); b=np.array([0,0,2*mc2])
    try: x=np.linalg.solve(A,b)
    except: continue
    if (x>=0).all(): mx=max(mx,x.max())
print('max single photon energy found',mx)
# (4) instance E1=0.80 mc^2 of the general formula cos(psi_min/2)=eps/(2-eps)
E1=0.8*mc2; S=2*mc2-E1
E2=np.linspace(E1/2+ (S-E1)/2*0+1e-9, S-1e-9,200001)  # 条件 |E2-E3|<=E1 の範囲
E2=E2[np.abs(2*E2-S)<=E1]; E3=S-E2
cospsi=(E1**2-E2**2-E3**2)/(2*E2*E3)
psi=np.degrees(np.arccos(np.clip(cospsi,-1,1)))
print('psi min',psi.min(),' at E2=',E2[np.argmin(psi)],' formula',2*np.degrees(np.arccos(E1/S)))
print('psi max',psi.max())

# ---- new (4): general eps, psi_min, limits ----
import sympy as sp
for eps in [0.05,0.3,0.8,0.97]:
    E1=eps*mc2; S=2*mc2-E1
    E2=np.linspace(0,S,400001); E3=S-E2
    ok=(np.abs(E2-E3)<=E1)&(E2>0)&(E3>0); E2=E2[ok]; E3=E3[ok]
    psi=np.degrees(np.arccos(np.clip((E1**2-E2**2-E3**2)/(2*E2*E3),-1,1)))
    k=np.argmin(psi)
    print(' eps=%.2f psi_min num %.3f  formula %.3f  E2 at min/mc2 %.4f (expect %.4f)  psi_max %.2f'%(eps,psi.min(),2*np.degrees(np.arccos(eps/(2-eps))),E2[k]/mc2,(2-eps)/2,psi.max()))
e=sp.symbols('epsilon',positive=True)
pm=2*sp.acos(e/(2-e))
print('limits psi_min: eps->1',sp.limit(pm,e,1),' eps->0',sp.limit(pm,e,0))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 記述欄の式・数値：名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
from scipy.optimize import minimize_scalar
_cos=lambda a,b,c: (a*a-b*b-c*c)/(2*b*c)                                    # 運動量の和 0 から、b と c のなす角の余弦（mc^2 単位）
def _cm(s):                                                                # E2 を動かして cosψ の最大（ψ の最小）を探す
    ep=float(s[e]); f=lambda q:-_cos(ep,q,2-ep-q)
    q=minimize_scalar(f,bounds=(1-ep+1e-12,1-1e-12),method='bounded',options={'xatol':1e-10}); return q.x,-q.fun
check(__file__, [('4','cos(ψ_min/2)',lambda s: np.sqrt((1+_cm(s)[1])/2))], vals=[{e:.37},{e:.83}])
# (2) 運動量の和 0（2成分）とエネルギー保存を解く
_x=sp.symbols('E1:4'); _th=[0,sp.pi/2,sp.pi/2+3*sp.pi/4]
_so=sp.solve([sum(q*sp.cos(a) for q,a in zip(_x,_th)),sum(q*sp.sin(a) for q,a in zip(_x,_th)),sum(_x)-2],_x)
_x2=sp.symbols('x2'); _r2=sp.solve(sp.Eq((e**2-_x2**2-(2-e-_x2)**2),-2*_x2*(2-e-_x2)),_x2); assert len(_r2)==2   # cosψ=-1 になる E2
_r2=sorted(_r2,key=lambda q:-q.subs(e,.4)); _ve=[{e:.37},{e:.83}]
_s2=sp.sqrt(2)
_tab=[('2 E1',_so[_x[0]],2-_s2,[{}]), ('2 E2',_so[_x[1]],2-_s2,[{}]), ('2 E1 近似',round(float(_so[_x[0]]),2),.59,[{}]),
      ('2 E3',_so[_x[2]],2*(_s2-1),[{}]), ('2 E3 近似',round(float(_so[_x[2]]),2),.83,[{}]), ('3 上限',round(mx/mc2,3),1,[{}]),
      ('4 ψ=180° の E2',_r2[0],1,_ve), ('4 ψ=180° の E3',_r2[1],1-e,_ve)]
_cmp(_tab)
for _s in _ve: assert _ok(_cm(_s)[0],(2-_s[e])/2,1e-4)                      # 最小のとき E2=E3=(2-ε)/2
for _q in (.1,.37,.5,.9): assert _ok(_cos(1,_q,1-_q),1)                     # E1=mc^2 なら残り2個は同じ向き（分け方によらない）
_an=lambda ep: np.degrees(np.arccos(np.clip(_cm({e:ep})[1],-1,1)))
assert mx<=mc2*(1+1e-9) and _an(1-1e-6)<.3 and _an(1e-4)>179.9              # ε→1 で 0、ε→0 で 180°
print('PHY-NUC-014：答えの式',len(_tab),'個と一致')

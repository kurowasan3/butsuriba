# O20262-1 verification: constant-voltage Hall sensor and tilted rotation
import sympy as sp, numpy as np
n,q,rho,VE,L,d,h,B,c,v=sp.symbols('n q rho V_E L d h B c v',positive=True)
E=VE/L
csol=sp.solve(sp.Eq(n*q*(q*E/c),E/rho),c)[0]; print('c=',csol)
vd=q*E/csol; VH=sp.simplify(vd*B*d); print('V_H=',VH)
I=sp.simplify(n*q*vd*d*h); print('I=',I, ' check IB/(nqh)=',sp.simplify(I*B/(n*q*h)-VH))
K=float((VH/B).subs({VE:10.0,d:1e-2,L:1e-2,n:5e19,q:1.6e-19,rho:2.0})); print('K=',K)
eps=np.radians(30); Vmax,Vmin=5.0e-6,-27.0e-6
Bh=(Vmax-Vmin)/(2*K*np.cos(eps)); Bv=-(Vmax+Vmin)/(2*K*np.sin(eps))
print('Bh=',Bh,'Bv=',Bv,'dip=',np.degrees(np.arctan2(Bv,Bh)))
# forward model check
th=np.radians(np.arange(0,360,0.01)); thN=np.radians(70)
nvec=np.stack([np.cos(eps)*np.cos(th-thN),np.cos(eps)*np.sin(th-thN),np.sin(eps)*np.ones_like(th)])
Bvec=np.array([Bh,0,-Bv])
V=K*(Bvec@nvec)
print('max',V.max(),'at',np.degrees(th[V.argmax()]),' min',V.min(),'at',np.degrees(th[V.argmin()]))
pos=np.degrees(th[V>0]); print('positive range',pos.min(),pos.max())
print('acos(11/16)=',np.degrees(np.arccos(11/16)))
print('critical eps =90-dip:',90-np.degrees(np.arctan2(Bv,Bh)))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))
_Be,_EH=sp.symbols('B_e E_H',real=True)
_vq=q*E/csol                         # 正孔の速さ
_Fy=(q*sp.Matrix([0,_EH,0])+q*sp.Matrix([_vq,0,0]).cross(sp.Matrix([0,0,_Be])))[1]   # 幅方向の力（電流 x、e が z）
_VH=sp.Abs(sp.solve(_Fy,_EH)[0])*d                                                   # つり合いからホール電圧の大きさ
_Rr=rho*L/(d*h); _Iq=n*q*_vq*d*h; assert sp.simplify(_Iq-VE/_Rr)==0
_J=sp.symbols('J',positive=True); _VJ=sp.Abs(_Be)*d*_J/(n*q*d*h)                     # 電流 J 一定のとき v=J/(nqdh)
_half=lambda e: sp.simplify(e.subs(h,h/2)/e)
_Kq,_Bhs,_Bvs,_ep,_t,_tN=sp.symbols('K B_h B_v epsilon theta theta_N',real=True)
_ev=sp.Matrix([sp.cos(_ep)*sp.cos(_t),sp.cos(_ep)*sp.sin(_t),sp.sin(_ep)]); _Bg=sp.Matrix([_Bhs*sp.cos(_tN),_Bhs*sp.sin(_tN),-_Bvs])   # z 鉛直上向き、方位は上から見て反時計回り
_V=_Kq*_ev.dot(_Bg)
_Kn=float((_VH/sp.Abs(_Be)).subs({VE:10.0,L:1e-2,d:1e-2,n:5e19,q:1.6e-19,rho:2.0,_Be:1.0}))
# (4) V(70°)=+5.0μV が最大、V(250°)=-27.0μV が最小：3つの未知数 (Bh cosθN, Bh sinθN, Bv) を直接解く
_rad=np.radians; _ce,_se=np.cos(_rad(30)),np.sin(_rad(30))
_A=_Kn*np.array([[_ce*np.cos(_rad(70)),_ce*np.sin(_rad(70)),-_se],[_ce*np.cos(_rad(250)),_ce*np.sin(_rad(250)),-_se],[-_ce*np.sin(_rad(70)),_ce*np.cos(_rad(70)),0]])
_g=np.linalg.solve(_A,[5.0e-6,-27.0e-6,0]); _Bhn=np.hypot(_g[0],_g[1]); _Bvn=_g[2]; _tNn=np.degrees(np.arctan2(_g[1],_g[0])); _dip=np.degrees(np.arctan(_Bvn/_Bhn))
_sf=lambda x: float(f'{x:.1e}')                                                      # 有効数字2桁
# (6) すべての方位で V≦0 になる最小の ε を走査で求める
_Vn=lambda ed,td: _Kn*(_Bhn*np.cos(_rad(ed))*np.cos(_rad(td-_tNn))-_Bvn*np.sin(_rad(ed)))
_td=np.arange(0,360,.5); _eg=np.arange(30,90.001,.01); _neg=np.array([_Vn(_e,_td).max()<=0 for _e in _eg])
_ec=_eg[_neg.argmax()]; assert not _neg[:_neg.argmax()].any() and _neg[_neg.argmax():].all()      # いったん V≦0 になると、その先もずっと V≦0
_vals=[{n:1.7,q:.6,rho:2.3,VE:3.1,L:1.9,d:.7,_Be:-1.3,_Kq:.8,_Bhs:1.4,_Bvs:.9,_ep:.5,_t:2.2,_tN:.7}, {n:.9,q:1.6,rho:.4,VE:2.2,L:.6,d:1.1,_Be:.45,_Kq:1.7,_Bhs:.8,_Bvs:1.5,_ep:1.1,_t:4.9,_tN:5.6}]
check(__file__, [('1','c',csol), ('2','V_H',_VH), ('2','(i) V_Hの倍率',_half(_VH)), ('2','(i) 消費電力の倍率',_half(VE**2/_Rr)),
      ('2','(ii) V_Hの倍率',_half(_VJ)), ('2','(ii) 消費電力の倍率',_half(_J**2*_Rr)), ('3','V',_V),
      ('4','θ_N',_tNn), ('4','B_h',_sf(_Bhn)), ('4','B_v',_sf(_Bvn)), ('4','I',round(_dip)), ('6','角',round(_ec))], vals=_vals)
_fg=np.arange(0,360,.01); _pg=_fg[_Vn(30,_fg)>0]; assert np.allclose(np.diff(_pg),.01)            # V>0 は1つの区間だけ
_tex=[('4 K',_Kn,0.625), ('5 下端',round(_pg.min()),23), ('5 上端',round(_pg.max()),117)]
for _n,_c,_f in _tex: assert _ok(_f,_c), _n                                          # 記述・不等式の欄（名前、計算、答え）
assert [_i for _i in range(360) if _Vn(30,_i)>0]==list(range(24,117))                # 整数の度で V>0 は 24°〜116°
_ang=lambda ed: min(np.degrees(np.arccos(np.clip((np.cos(_rad(ed))*np.cos(_rad(_td-_tNn))*_Bhn-np.sin(_rad(ed))*_Bvn)/np.hypot(_Bhn,_Bvn),-1,1))))
assert _ang(_ec+.05)>90 and _ang(_ec-.05)<90                                         # e と地磁気のなす角の最小値が 90° をまたぐ
print('近似前の値 K',_Kn,'Bh',_Bhn,'Bv',_Bvn,'I',_dip,'零点',_pg.min(),_pg.max(),'角',90-_dip)

# Q166-1 地磁気中を水平飛行する航空機の誘導起電力（ベクトルで直接計算）
import numpy as np
v=250.0; w=60.0; h=12.0; L=50.0
def field(lat_deg,B0):
    lam=np.radians(lat_deg)
    # x: east, y: north, z: up. dipole: horizontal north B0 cos(lam), vertical 2B0 sin(lam) downward in north hemisphere
    return np.array([0.0, B0*np.cos(lam), -2*B0*np.sin(lam)])
def emfs(lat,B0,heading_deg):
    psi=np.radians(heading_deg)     # heading measured from north toward east
    fwd=np.array([np.sin(psi),np.cos(psi),0.0]); up=np.array([0,0,1.0]); left=np.cross(up,fwd)
    F=np.cross(v*fwd,field(lat,B0))  # force per unit charge on positive charges = v x B ; E_eq inside = -(v x B)
    # potential difference phi(left)-phi(right): positive charges pushed toward +F side -> that side higher potential
    return dict(wing_left_minus_right=np.dot(F,left)*w, top_minus_bottom=np.dot(F,up)*h, nose_minus_tail=np.dot(F,fwd)*L)
B0=3.0e-5
for hd in [0,45,90,180,270]:
    print('lat30 heading',hd, {k:round(x,4) for k,x in emfs(30,B0,hd).items()})
# part: southern hemisphere, heading east: right wing higher by 0.40 V, top higher by 0.10 V -> lat, B0
tanl=h*0.40/(2*w*0.10); lam=np.degrees(np.arctan(tanl)); B0s=0.10/(v*h*np.cos(np.radians(lam)))
print('tan lam=',tanl,' lam=',lam,' B0=',B0s)
print('check:',emfs(-lam,B0s,90))
print('dip angle tanI=2tan lam ->',np.degrees(np.arctan(2*tanl)))

# 登録した答えとの照合（記述だけの問題なので、答えの式・数値と assert で比べる）
from scipy.optimize import fsolve
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_r2=lambda x: float(f'{float(x):.1e}')      # 有効数字2桁に丸める
_k=('wing_left_minus_right','top_minus_bottom','nose_minus_tail')
# (2) 向きを1度ずつ変えて、上下の電位差が最大になる向きをさがす
_tb=np.array([abs(emfs(30,B0,_h)[_k[1]]) for _h in range(360)])
assert set(np.where(_tb>_tb.max()*(1-1e-9))[0])=={90,270}
# (3) 測った2つの電位差になる緯度（北が正）と B0 を、ベクトルの計算から数値で解く
_la,_b5=fsolve(lambda z: [emfs(z[0],z[1]*1e-5,90)[_k[0]]+.40, emfs(z[0],z[1]*1e-5,90)[_k[1]]-.10],[-10.,3.],xtol=1e-13)
assert -90<_la<0 and _b5>0                  # 南半球
_tex=[('2a',_r2(emfs(30,B0,0)[_k[0]]),.45), ('2b',_r2(_tb.max()),7.8e-2), ('3 tan',np.tan(np.radians(-_la)),.40), ('3 B0',_r2(_b5*1e-5),3.6e-5)]
# (4) 翼・導線・電圧計を1周する閉じた回路の起電力（機体と一緒に動く、どんな形でも）
_F=np.cross(v*np.array([.6,.8,0]),field(30,B0)); _loop=np.array([[0,0,0],[-48,36,0],[-30,30,2.],[-9,14,-1.5],[-3,1,1.]])
_tex+=[('4',sum(np.dot(_F,_loop[(_i+1)%5]-_loop[_i]) for _i in range(5)),0.)]
assert _ok(np.dot(_F,_loop[1]-_loop[0]),emfs(30,B0,np.degrees(np.arctan2(.6,.8)))[_k[0]])     # 翼だけなら (2) の値
# (1) きりの悪い値で比べる（符号は、左の翼端・上面・機首が高いときを正とする）
for v,w,h,_B,_l,_p in [(231.,47.,9.3,3.7e-5,37.,64.), (187.,33.,6.1,2.9e-5,58.,163.), (263.,52.,7.7,4.3e-5,21.,251.)]:
    _e=emfs(_l,_B,_p); _L,_P=np.radians(_l),np.radians(_p)
    _tex+=[('1a',_e[_k[0]],2*v*_B*w*np.sin(_L)), ('1b',_e[_k[1]],v*_B*h*np.cos(_L)*abs(np.sin(_P))*(1 if _p<180 else -1)), ('1c',_e[_k[2]],0.)]
for _n,_c,_f in _tex: assert _ok(_f,_c), _n
print('PHY-IND-039：答えの',len(_tex),'個の式・数値と一致')

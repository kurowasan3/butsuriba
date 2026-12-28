import numpy as np
e=1.6e-19; I=2.0e-3; B=0.50; h=0.50e-3; w=2.0e-3; s=0.20e-3
Vp,Vm=0.30e-3,2.10e-3
V0=(Vp+Vm)/2; VH=(Vm-Vp)/2
n=I*B/(e*h*VH); rho=V0*w*h/(I*s); mu=1/(n*e*rho)
Bstar=V0/(VH/B)
print('V0',V0,'VH',VH,'n',n,'rho',rho,'mu',mu,'B*',Bstar,' s/(w mu)',s/(w*mu),' tan at 0.5T',mu*B,np.degrees(np.arctan(mu*B)))
# independent forward model: electrons, drift velocity, fields, potential difference P(0,0)-Q(s,w)
vd=I/(n*e*w*h)           # electrons move -x
def reading(Bz):
    Ex=rho*I/(w*h)        # along +x (current direction)
    # force balance on electron in y: (-e)(Ey + (v x B)_y)=0 ; v=(-vd,0,0), B=(0,0,Bz): (v x B)_y = -(-vd*Bz)= vd*Bz
    Ey=-vd*Bz
    phi=lambda x,y: -Ex*x-Ey*y
    return phi(0,0)-phi(s,w)
print('forward model V(+B),V(-B),V(B*)',reading(B),reading(-B),reading(Bstar))

# 登録した答えとの照合（採点欄が無いので、答えの数値・式を表にして比べる）
from scipy.optimize import brentq
_r2=lambda x: float(f'{x:.1e}')          # 有効数字2桁に丸める
_ok=lambda a,b: abs(float(a)-float(b))<=1e-9*abs(float(b))
def _fld(sg,nn,rr,Bz):                   # 電流 +x、磁場 +z、担い手の電荷 sg*e。横に曲がらない電場
    vv=np.array([sg*I/(nn*e*w*h),0,0]); return rr*I/(w*h),-np.cross(vv,[0,0,Bz])[1]
_V=lambda sg,nn,rr,Bz: float(np.dot(_fld(sg,nn,rr,Bz),[s,w]))      # V_P−V_Q = ∫E·dr（P(0,0)→Q(s,w)）
_V0=(Vp+Vm)/2; _VH=(Vp-Vm)/2             # B で変わらない部分と B に比例する部分（B>0 のとき）
_sg=[k for k in (1,-1) if _V(k,1e22,0,B)*_VH>0]; assert _sg==[-1] and _VH<0      # (1) 負。B>0 で P 側が低くなる
_n=1e22*_V(-1,1e22,0,B)/_VH; _rho=_V0/_V(-1,_n,1,0)
assert abs(_V(-1,_n,_rho,B)-Vp)<1e-12 and abs(_V(-1,_n,_rho,-B)-Vm)<1e-12
_mu=I/(_n*e*w*h)/_fld(-1,_n,_rho,0)[0]
_Bs=brentq(lambda b: _V(-1,_n,_rho,b),-5,5,xtol=1e-14)
_Ex,_Ey=_fld(-1,_n,_rho,_Bs); _tan=-_Ey/_Ex      # 等電位線の向き (−Ey,Ex)：y 軸から +x 側（下流側）への傾き
_tex=[('1 V0/mV',_r2(_V(-1,_n,_rho,0)*1e3),1.2), ('1 B に比例する部分/mV',_r2(abs(_VH)*1e3),.90), ('2 n',_r2(_n),1.4e22), ('3 rho',_r2(_rho),3.0e-3), ('3 mu',_r2(_mu),.15),
      ('4 B*',_r2(_Bs),.67), ('4 tan（式）',_tan,s/w), ('4 tan（値）',_r2(_tan),.10), ('4 mu B*',_mu*_Bs,s/w)]
for _m,_c,_f in _tex: assert _ok(_f,_c), _m      # 名前、計算、答え
assert _ok(_r2(1/(1.4e22*e*3.0e-3)),.15) and _ok(_r2(.15*.67),.10)               # 丸めた値から求めても最後の桁は同じ
print('PHY-MAG-009：答えの式・数値',len(_tex),'個と一致')

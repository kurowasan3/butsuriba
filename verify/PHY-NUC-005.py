# N64-1: alpha decay with excited daughter levels; recoil correction
import sympy as sp
u=931.5
mTh,mRa,mHe=228.028741,224.020211,4.002603
Q=(mTh-mRa-mHe)*u; print('Q=',Q)
# split from rest (masses ~ mass numbers) - symbolic check
ma,mY,Qs,va,vY=sp.symbols('m_a m_Y Q v_a v_Y',positive=True)
s=sp.solve([sp.Eq(ma*va,mY*vY),sp.Eq(ma*va**2/2+mY*vY**2/2,Qs)],[va,vY],dict=True)[0]
Ka=sp.simplify(ma*s[va]**2/2); print('K_alpha =',Ka)
K0=Q*224/228; print('predicted main alpha KE',K0)
# with exact masses
print('exact-mass ratio',Q*mRa/(mRa+mHe))
Ks=[5.423,5.340,5.177]
Qeff=[k*228/224 for k in Ks]; print('Q_eff',Qeff)
E1=(Ks[0]-Ks[1])*228/224; E2=(Ks[0]-Ks[2])*228/224
print('E1*,E2* (MeV)',E1,E2,' E2-E1',E2-E1)
print('recoil KE of daughter main',Ks[0]*4/224,' total Q from K0',Qeff[0])
# gamma recoil correction for 84 keV from Ra-224 (Mc^2 = 224*931.5)
Mc2=224*u; print('gamma recoil shift (keV)',1e3*E1**2/(2*Mc2))
# naive error
print('naive ΔK',Ks[0]-Ks[1],' rel err',((Ks[0]-Ks[1])-E1)/E1)

# 登録した答えとの照合（数値は答えの桁に丸めて比べる）
_sig=lambda x,n: float(f'{float(x):.{n-1}e}')
_fr=float(Ka.subs({ma:4,mY:224,Qs:1})); _ry=1-_fr                 # α と Ra への分配（運動量・エネルギー保存 Ka から）
_e1,_e2=83.0/_fr,246.0/_fr                                         # ΔK=ΔQ×分配 → E*（keV）
_lev=[0,_e1,_e2]; _gam=sorted(_a-_b for _a in _lev for _b in _lev if _a>_b)      # 準位の組をすべて試す
assert len(_gam)==3
_rec=(_e1/1e3)**2/(2*224*u)*1e3                                    # γ の反跳 E²/(2Mc²)（keV）
_kRa=5.423*_ry/_fr*1e3                                             # K0（測定値）から、keV
_tex=[('1 Q',_sig(Q,3),5.52), ('2 係数',_fr,224/228), ('2 K0',_sig(Q*_fr,3),5.42), ('3 E1',_sig(_e1,3),84.5), ('3 E2',_sig(_e2,3),250),
      ('4 γ1',_sig(_gam[0],3),84.5), ('4 γ2',_sig(_gam[2],3),250), ('4 γ3',_sig(_gam[1],3),166), ('4 反跳',_sig(_rec,1),2e-5),
      ('5 誤差 %',_sig((_e1-83.0)/_e1*100,2),1.8), ('5 Ra',_sig(_kRa,3),96.8)]     # 名前、計算、答え
for _n,_c,_a in _tex: assert abs(_c-_a)<=1e-9*abs(_a), (_n,_c,_a)
assert 83.0<_e1<_kRa and _rec<1e-6*_e1                             # 小さく見積もる、Ra の運動エネルギーは E1* より大きい、反跳は無視できる
assert abs(Q*_fr-5.423)<.005                                       # (2) の計算値と測定値
print('PHY-NUC-005：答えの式',len(_tex),'個と一致','  Ra の運動エネルギー（keV）：K0 から',_kRa,' Q から',Q*_ry*1e3)

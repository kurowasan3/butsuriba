# N50-1: Hall element (sign, n, surface charge) vs electromagnetic flowmeter
import numpy as np
e=1.6e-19
a,b,c=2.0e-3,5.0e-3,2.0e-4   # width(x), length(y), thickness(z)
I,B,VH=4.0e-3,0.50,25e-3
eps=1.0e-10
# sign: current +y, B +z. For carrier q with velocity v (parallel to current if q>0, antiparallel if q<0)
for q in [+1,-1]:
    v=np.array([0,1,0])*np.sign(q)       # drift direction
    F=q*np.cross(v,[0,0,1])
    print('carrier sign',q,'force dir',F,'-> accumulates on', '+x face' if F[0]>0 else '-x face',
          '; +x face potential', 'higher' if q>0 else 'lower')
n=I*B/(e*c*VH); vd=VH/(B*a)
print('n =',n,' drift v =',vd,' check I = e n a c v =',e*n*a*c*vd)
E=VH/a; sigma=eps*E; N=sigma/e
print('E =',E,'sigma =',sigma,'excess per m^2 =',N,' n*a =',n*a,' ratio =',N/(n*a))
# flowmeter
D,h,Bf,Vf=2.0e-2,1.0e-2,0.20,2.0e-3
u=Vf/(Bf*D); print('u =',u,' flow rate =',u*D*h)
for q in [+1,-1]:
    F=q*np.cross([0,1,0],[0,0,1]); print('ion sign',q,'force',F)

# 登録した答えとの照合（採点欄が無いので、答えの数値・式を表にして比べる）
_r2=lambda x: float(f'{x:.1e}')          # 有効数字2桁に丸める
_ok=lambda a,b: abs(float(a)-float(b))<=1e-9*abs(float(b))
def _hall(sg,nn,aa,cc):                  # 電流 +y、磁場 +z。担い手が横に曲がらない電場から V_Q−V_P
    vv=np.array([0,sg*I/(nn*e*aa*cc),0]); Ex=-np.cross(vv,[0,0,B])[0]      # q(E+v×B)=0 の x 成分
    return Ex*aa                         # P は +x 側：V_Q−V_P = ∫E dx
_sg=[k for k in (1,-1) if _hall(k,1e21,a,c)>0]; assert _sg==[-1]           # (1) Q が高いのは負のときだけ
_n=1e21*_hall(-1,1e21,a,c)/VH; _v=I/(_n*e*a*c); assert abs(_hall(-1,_n,a,c)-VH)<1e-12
_N=eps*VH/a/e                            # (4) σ=εE、個数は σ/e
def _flow(q,uu,BB,DD): return np.cross([0,uu,0],[0,0,BB])[0]*DD            # (5) E=−v×B、V_G−V_K = −∫E dx（G は +x 側）
_u,_B1,_D1=.83,.31,.047
assert _flow(1,_u,_B1,_D1)==_flow(-1,_u,_B1,_D1)>0                         # G が高い。イオンの符号によらない
assert [np.sign(q*np.cross([0,1,0],[0,0,1])[0]) for q in (1,-1)]==[1,-1]   # 正イオンは G 側、負イオンは K 側へ
_Q=Vf/_flow(1,1,Bf,D)*D*h
_tex=[('2 n',_r2(_n),2.5e21), ('2 v',_r2(_v),25), ('3 a半分',_hall(-1,_n,a/2,c)/VH,1), ('3 c半分',_hall(-1,_n,a,c/2)/VH,2),
      ('4 個数',_r2(_N),7.8e9), ('4 倍率',_r2(_N/(_n*a*b*c/(b*c))),1.6e-9), ('5 電位差',_flow(1,_u,_B1,_D1),_u*_B1*_D1), ('6 流量',_r2(_Q),1.0e-4)]
for _m,_c,_f in _tex: assert _ok(_f,_c), _m      # 名前、計算、答え
assert _ok(_r2(7.8e9/5.0e18),1.6e-9)     # 丸めた値から求めても最後の桁は同じ
assert _ok(_hall(-1,2*_n,a,c)*2,VH)      # (7) [A] は n に反比例
print('PHY-MAG-003：答えの式・数値',len(_tex),'個と一致')

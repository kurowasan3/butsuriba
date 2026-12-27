# M54-1: straight-line process, unknown Cv inferred from heat-switch point
import sympy as sp, numpy as np
P0,V0,c,V,nR=sp.symbols('P0 V0 c V nR',positive=True)  # c = Cv/R
P=P0*(5-V/V0)
T=P*V/nR
Vt=sp.solve(sp.diff(T,V),V)[0]; print('Tmax at',Vt,' Tmax',sp.simplify(T.subs(V,Vt)))
dQdV=c*sp.diff(P*V,V)+P   # dQ = c d(PV) + P dV
Vs=sp.solve(dQdV,V)[0]; print('switch V',sp.simplify(Vs))
cs=sp.solve(sp.Eq(Vs,sp.Rational(35,12)*V0),c); print('c from Vs=35/12 V0:',cs)
cc=cs[0]
print('Vs - Vt =',sp.simplify(Vs-Vt))
Qf=lambda a,b: sp.integrate(dQdV.subs(c,cc),(V,a,b))
Qabs=sp.simplify(Qf(V0,Vs.subs(c,cc))); Qrel=sp.simplify(Qf(Vs.subs(c,cc),4*V0))
print('Q absorbed',Qabs,float(Qabs/(P0*V0)),' Q released(signed)',Qrel,float(Qrel/(P0*V0)))
# check via first law ΔU + W
dU=cc*(P0*4*V0-4*P0*V0); Wt=sp.integrate(P,(V,V0,4*V0)); print('net Q',sp.simplify(Qabs+Qrel),' dU+W',sp.simplify(dU+Wt))
# heat between Vt and Vs while T falls
Qmid=sp.simplify(Qf(Vt,Vs.subs(c,cc))); print('Q in Tmax->Vs',Qmid, ' dU there',sp.simplify(cc*(P*V).subs(V,Vs.subs(c,cc))-cc*(P*V).subs(V,Vt)))
# numeric check: discrete heat increments for monatomic vs diatomic
for cn in [1.5,2.5]:
    Vg=np.linspace(1,4,300001); Pg=5-Vg; U=cn*Pg*Vg
    dQ=np.diff(U)+0.5*(Pg[1:]+Pg[:-1])*np.diff(Vg)
    idx=np.where(dQ<0)[0][0]; print('c',cn,'switch numeric',Vg[idx],'formula',5*(cn+1)/(2*cn+1))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_n0,_R,_C=sp.symbols('n R C_V',positive=True)
_vals=[{P0:1.13e5,V0:.0137,_n0:.7,_R:8.31,_C:17.3}, {P0:8.7e4,V0:.0061,_n0:.31,_R:8.31,_C:29.9}]
assert len(cs)==1 and not Vt.has(c) and not T.subs(V,Vt).has(c)          # (1) は C_V によらない
check(__file__, [('1','体積',Vt), ('1','T_max',T.subs(V,Vt).subs(nR,_n0*_R)), ('2','V_s',Vs.subs(c,_C/_R)), ('3','C_V',cc*_R),
                 ('4','吸収',Qabs), ('4','放出',-Qrel), ('5','吸収した熱量',Qmid)], vals=_vals)
assert _ok(dQ[dQ>0].sum(),(Qabs/(P0*V0)),1e-6) and _ok(-dQ[dQ<0].sum(),-Qrel/(P0*V0),1e-6)      # 数値積分（C_V=5R/2）
assert _ok(dQ[(Vg[:-1]>=2.5-1e-9)&(dQ>0)].sum(),Qmid/(P0*V0),1e-5) and _ok(Vg[idx],35/12,1e-5)
assert np.all(np.diff(np.sign(dQ[dQ!=0]))<=0)               # 吸収→放出の切り替わりは1回だけ
_Va=Vs.subs(c,cc); _dU=cc*((P*V).subs(V,_Va)-(P*V).subs(V,Vt)); _Wm=sp.integrate(P,(V,Vt,_Va))
assert sp.simplify(_dU/(P0*V0))<0 and sp.simplify(Qmid/(P0*V0))>0 and sp.simplify(_Wm-(Qmid-_dU))==0      # (5) 仕事＝吸収した熱＋内部エネルギーの減少
assert all(float(((Vs-Vt)/V0).subs(c,q))>0 for q in (.5,1.5,2.5,3.7,20))

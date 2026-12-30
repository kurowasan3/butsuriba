# S0513-1 verification: piecewise-linear transistor amplifier
import sympy as sp, numpy as np
Vin,Vm,g,RA,RC,RE,beta,E,IB=sp.symbols('V_in V_m g R_A R_C R_E beta E I_B',positive=True)
# active region, no R_E
IBs=sp.solve(sp.Eq(Vin, RA*IB + Vm + IB/g), IB)[0]
Vout=E-RC*beta*IBs
K=sp.simplify(-sp.diff(Vout,Vin)); print('K =',K)
V2=sp.solve(sp.Eq(Vout,0),Vin)[0]; print('V2 =',sp.simplify(V2), ' check Vm+E/K:',sp.simplify(V2-(Vm+E/K)))
# (3) max undistorted amplitude: Vm+vs<=VB<=V2-vs
vsmax=sp.simplify((V2-Vm)/2); print('vs_max =',vsmax, ' VB =',sp.simplify(Vm+vsmax))
# (3b) VB = Vm + E/(4K), vs = E/(2K): fraction of period with Vin<Vm
th=np.linspace(0,2*np.pi,2000001)
Kn=5.0;En=10.0;Vmn=0.6
VB=Vmn+En/(4*Kn); vs=En/(2*Kn)
vin=VB+vs*np.sin(th)
def vout(v):
    return np.clip(En-Kn*(v-Vmn),0,En)
vo=vout(vin)
print('fraction stuck at E:',np.mean(vin<Vmn),' fraction at 0:',np.mean(vin>Vmn+En/Kn))
# brute force: max vs without clipping over VB grid
best=0;bestVB=None
for VBt in np.linspace(Vmn,Vmn+En/Kn,2001):
    vsm=min(VBt-Vmn,Vmn+En/Kn-VBt)
    if vsm>best: best=vsm;bestVB=VBt
print('numeric vs_max',best,' expected',En/(2*Kn),' VB',bestVB,' expected',Vmn+En/(2*Kn))
# (4) with emitter resistor
IC=beta*IB
IB4=sp.solve(sp.Eq(Vin, RA*IB + Vm + IB/g + RE*(IB+IC)), IB)[0]
VC=E-RC*beta*IB4
K4=sp.simplify(-sp.diff(VC,Vin)); print('K4 =',K4)
print('beta->oo :',sp.limit(K4,beta,sp.oo))
# direct numeric check of K4 with numbers by solving full nonlinear (active) equations
vals={g:0.02,RA:1000,RC:2000,RE:100,beta:150,E:12,Vm:0.6}
f=sp.lambdify(Vin,VC.subs(vals))
print('K4 numeric (finite diff):',-(f(1.01)-f(1.0))/0.01,' formula:',float(K4.subs(vals)))

# 登録した答えとの照合（キルヒホッフの法則を状態ごとに解き、状態の仮定と矛盾しないものを選ぶ）
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
VS,_V1,_V2,_ib,_ic,_vb,_vc,_ve=sp.symbols('V_S V_1 V_2 i_B i_C v_B v_C v_E',real=True)
_eq=[Vin-RA*_ib-_vb, VS-RC*_ic-_vc, _ve-RE*(_ib+_ic)]       # 入力側、出力側、E と接地の間（v は接地からの電位）
_st={'遮断':[_ib,_ic],'能動':[_ib-g*(_vb-_ve-Vm),_ic-beta*_ib],'飽和':[_ib-g*(_vb-_ve-Vm),_vc-_ve]}
_un=[_ib,_ic,_vb,_vc,_ve]; _so={k:sp.solve(_eq+e,_un,dict=True)[0] for k,e in _st.items()}
_act=_so['能動'][_vc]; _a0=sp.simplify(_act.subs(RE,0)); _dv=lambda e: sp.simplify(sp.diff(e,Vin))
_v1=sp.solve(_so['能動'][_ib].subs(RE,0),Vin)[0]; _v2=sp.solve(_a0,Vin)[0]
_Ap=-_dv(_act); assert _dv(_a0).subs({g:1,RA:1,RC:1,beta:1})<0                     # 出力は入力と逆向きに変わる＝逆位相
def _out(p,re):                                             # 出力の関数（数値）。矛盾しない状態がただ1つであることも見る
    q={**{k:v for k,v in p.items() if k not in (_V1,_V2)},RE:re}
    F={k:sp.lambdify(Vin,[s[w].subs(q) for w in _un],'numpy') for k,s in _so.items()}
    def f(v):
        v=np.asarray(v,float); S={k:np.array([np.broadcast_to(w,v.shape) for w in h(v)]) for k,h in F.items()}
        ok=np.array([S['遮断'][2]-S['遮断'][4]<=q[Vm], (S['能動'][0]>-1e-13)&(S['能動'][3]>S['能動'][4]-1e-11), (S['飽和'][0]>0)&(S['飽和'][1]<=q[beta]*S['飽和'][0])])
        n=ok.sum(0); jt=np.minimum(abs(S['能動'][0])*1e3,abs(S['能動'][3]-S['能動'][4]))<1e-9          # 状態のちょうど境目（丸めの範囲）
        assert np.all((n==1)|(jt&(n>1))); return np.where(ok[0],S['遮断'][3],np.where(ok[1],S['能動'][3],S['飽和'][3]))
    return f
_sets=[{Vm:.6137,g:.0213,RA:1031.,RC:2057.,RE:97.3,beta:47.1,VS:11.9},{Vm:.71,g:.0057,RA:433.,RC:871.,RE:211.,beta:83.,VS:5.3}]
_res=[]; _tt=np.arange(48)*2*np.pi/48; _sn=np.sin(_tt); _big=(np.arange(600000)+.5)*2*np.pi/600000
for _p in _sets:
    _a,_b=float(_v1.subs(_p)),float(_v2.subs(_p)); _p[_V1],_p[_V2]=_a,_b; _D=_b-_a; _f=_out(_p,0); _K=float(-_dv(_a0).subs(_p))
    _vv=np.linspace(0,_b+_D,7001); _w=_f(_vv); _mid=(_vv>_a)&(_vv<_b)                # (1) 答えの折れ線と比べる
    assert np.all(_w[_vv<=_a]==_p[VS]) and np.all(np.abs(_w[_vv>=_b])<1e-9)
    assert np.allclose(_w[_mid],(_p[VS]-_p[beta]*_p[g]*_p[RC]/(1+_p[g]*_p[RA])*(_vv-_p[Vm]))[_mid],rtol=0,atol=1e-9)
    _bv,_am=np.meshgrid(_a+_D*np.arange(-50,151)/100,_D*np.arange(1,151)/200,indexing='ij')      # (3) バイアスと振幅の総当たり
    _o=_f(_bv[...,None]+_am[...,None]*_sn); _c1=(_o*_sn).mean(-1)*2
    _good=(np.abs(_o-_o.mean(-1)[...,None]-_c1[...,None]*_sn).max(-1)<1e-9)&(np.abs(_c1)>1e-6)   # 出力が（一定でない）正弦波
    _k=np.argwhere(_good&(_am>_am[_good].max()-1e-9)); assert len(_k)==1; _k=tuple(_k[0])
    assert abs(_c1[_k]/_am[_k]+_K)<1e-6                     # (2) 正弦波の成分は −K 倍
    _y=_f(_a+_D/4+_am[_k]*np.sin(_big)); assert _y.min()>_p[VS]*.24                              # (4) 0 には張りつかない
    _h=_out(_p,_p[RE]); _v0=_p[Vm]+.1; _res.append((_am[_k],_bv[_k],(_y==_p[VS]).mean(),(_h(_v0)-_h(_v0+.01))/.01))
_pick=lambda i: lambda s: next(r[i] for p,r in zip(_sets,_res) if p is s or p==s)
assert all(abs(float(_Ap.subs(p))/r[3]-1)<1e-7 for p,r in zip(_sets,_res))          # (5) 差分とも一致
check(__file__,[('1','V_1',_v1),('1','V_2',_v2),('2','振幅の倍率',-_dv(_a0)),('3','v_max',_pick(0)),('3','V_b',_pick(1)),
      ('4','V_Sに張りつく時間の1周期に対する割合',_res[0][2]),('5',"A'",_Ap),('5',"β→∞でのA'",sp.limit(_Ap,beta,sp.oo))],vals=_sets,tol=1e-5)

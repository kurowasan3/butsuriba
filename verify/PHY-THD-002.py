# M50-1: Otto-type cycle without knowing gamma; max work at T_B = sqrt(T_A T_C)
import sympy as sp, numpy as np
TA,TB,TC,n,Cv,g,r=sp.symbols('T_A T_B T_C n C_V gamma r',positive=True)
TD=TA*TC/TB
# check adiabatic consistency: TB/TA = r^(g-1), TC/TD = r^(g-1)
print('TC/TD - TB/TA =',sp.simplify(TC/TD-TB/TA))
Qin=n*Cv*(TC-TB); Qout=n*Cv*(TD-TA)
W=sp.simplify(Qin-Qout); e=sp.simplify(W/Qin); print('W',W,' e',sp.factor(e))
# work by legs: adiabatic AB on gas nCv(TB-TA), CD by gas nCv(TC-TD)
Wlegs=n*Cv*(TC-TD)-n*Cv*(TB-TA); print('legs check',sp.simplify(Wlegs-W))
TBopt=sp.solve(sp.diff(W,TB),TB); print('TB opt',TBopt)
Wm=sp.simplify(W.subs(TB,sp.sqrt(TA*TC))); print('Wmax',sp.factor(Wm), sp.simplify(Wm-n*Cv*(sp.sqrt(TC)-sp.sqrt(TA))**2))
print('e at opt',sp.simplify(e.subs(TB,sp.sqrt(TA*TC))))
print('TD at opt',sp.simplify(TD.subs(TB,sp.sqrt(TA*TC))))
print('second derivative',sp.simplify(sp.diff(W,TB,2)))
# numeric check via explicit PV integration, gamma=7/5, n=1, R=8.31
R=8.31; gm=1.4; cv=R/(gm-1); TAn=300.; TCn=1200.
for TBn in [450.,600.,800.]:
    VA=1.0; VB=VA*(TAn/TBn)**(1/(gm-1))
    PA=R*TAn/VA; PB=PA*(VA/VB)**gm
    PC=PB*TCn/TBn; PD=PC*(VB/VA)**gm
    TDn=PD*VA/R
    # work by numeric integration
    Vs=np.linspace(VB,VA,200001)
    Wexp=np.trapezoid(PC*(VB/Vs)**gm,Vs); Wcomp=np.trapezoid(PA*(VA/Vs)**gm,Vs)
    Wnet=Wexp-Wcomp
    print(TBn,'TD num',TDn,'formula',TAn*TCn/TBn,'W num',Wnet,'formula',cv*(TCn-TBn-TAn*TCn/TBn+TAn),'r',VA/VB)
print('Wmax formula',cv*(np.sqrt(TCn)-np.sqrt(TAn))**2)

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_vals=[{TA:293,TB:540,TC:1310,n:.7,Cv:21.3,g:1.39}, {TA:311,TB:870,TC:1730,n:1.9,Cv:12.6,g:1.66}]
_r=(TB/TA)**(1/(g-1)); _TD=sp.simplify(TC/sp.powdenest(_r**(g-1),force=True))      # A→B の断熱で圧縮比を出し、C→D の断熱で T_D を出す
_in=n*Cv*(TC-TB); _out=n*Cv*(_TD-TA); _W=_in-_out; _e=_W/_in
_opt=[q for q in sp.solve(sp.diff(_W,TB),TB) if q.is_positive]; assert len(_opt)==1; _opt=_opt[0]
check(__file__, [('1','T_D',_TD), ('2','吸収する熱量',_in), ('2','放出する熱量',_out), ('2','W',_W), ('2','e',_e),
                 ('3','T_B',_opt), ('3','W_max',_W.subs(TB,_opt)), ('3','e',_e.subs(TB,_opt))], vals=_vals)
_rc=sp.solve(sp.Eq(sp.log(TA)+(g-1)*r,sp.log(TC)-(g-1)*r),r)[0]     # (4) T_B=T_D となる log(圧縮比)
_tex=[('4 T_B=T_D',_TD.subs(TB,_opt),_opt), ('4 圧縮比の境目',sp.exp(_rc),(TC/TA)**(1/(2*(g-1))))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
for _s in _vals:
    assert _s[TA]<_s[TB]<_s[TC] and _s[TA]<float(_out.subs(_s)/(_s[n]*_s[Cv]))+_s[TA]<_s[TC]     # B→C で吸収、D→A で放出
    _a,_c,_gm=_s[TA],_s[TC],_s[g]; _lim=float(_tex[1][2].subs(_s)); _rmax=(_c/_a)**(1/(_gm-1))
    for _x in np.linspace(1,_rmax,2003)[1:-1]:              # (4) 圧縮比の走査：T_D>T_B となるのは境目より小さいときだけ
        assert (_c/_x**(_gm-1)>_a*_x**(_gm-1))==(_x<_lim)
    _tb=np.linspace(_a,_c,20001); _w=(_c-_tb)-(_a*_c/_tb-_a)          # (3) W の走査：最大の位置
    assert _ok(_tb[np.argmax(_w)],_opt.subs(_s),1e-3)
_sn={TA:TAn,TB:TBn,TC:TCn,n:1,Cv:cv}                       # P-V グラフの数値積分（T_B=800 K）
assert _ok(TDn,_TD.subs(_sn)) and _ok(Wnet,_W.subs(_sn))

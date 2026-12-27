# O20083-1 : すきま容積のあるポンプでタンクを等温で加圧する
import sympy as sp, numpy as np
P0,V2,VT,a,n=sp.symbols('P0 V2 V_T a n',positive=True)
V1=a*V2
p=sp.Function('p')
# 漸化式 p_n (VT+V2) = p_{n-1} VT + P0 V1
r=VT/(VT+V2); ps=a*P0
pn=ps+(P0-ps)*r**n
print('check recurrence:',sp.simplify(pn.subs(n,n+1)*(VT+V2)-(pn*VT+P0*V1)))
# 逐次シミュレーション（モル数で追跡, 等温, RT=1）
def simulate(av,VTv,strokes,P0v=1.0,V2v=1.0):
    V1v=av*V2v; ptank=P0v; out=[]
    for i in range(strokes):
        ncyl=P0v*V1v            # 吸気後のシリンダー
        # 圧縮: 体積 V1->V2 を細かく
        Vs=np.linspace(V1v,V2v,200001); opened=False; ntank=ptank*VTv
        for Vc in Vs:
            pc=ncyl/Vc
            if not opened and pc>=ptank: opened=True; Vopen=Vc
            if opened:
                ptot=(ncyl+ntank)/(Vc+VTv); ncyl=ptot*Vc; ntank=ptot*VTv
        ptank=ntank/VTv; pdead=ncyl/V2v
        Vin=V2v*pdead/P0v       # 戻り行程で吸気弁が開く体積
        out.append((ptank,Vopen if opened else None,Vin))
    return out
res=simulate(5,9,20)
for i,(pt,vo,vi) in enumerate(res[:4]+res[13:15]):
    pass
for i in [0,1,2,12,13,14]:
    print('stroke',i+1,' tank p',round(res[i][0],6),' formula',float(pn.subs({a:5,P0:1,V2:1,VT:9,n:i+1})),' outlet opens V',res[i][1],' inlet opens V',round(res[i][2],5))
nmin=sp.log(4)/sp.log(sp.Rational(10,9)); print('n>=',float(nmin))
print('first exceed 4P0 at stroke', next(i+1 for i,x in enumerate(res) if x[0]>=4))
# 出口弁が開く体積 (n回目の圧縮): V1 P0/p_{n-1}
print('outlet open vol formula stroke2:',float((5*1*1/pn).subs({a:5,P0:1,V2:1,VT:9,n:1})))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-9
def _cmp(tab):                           # 名前、計算、答え、値の組
    for nm,c,w,vs in tab:
        for s_ in vs: assert _ok(sp.sympify(c).subs(s_),sp.sympify(w).subs(s_)), nm
def _pump(P,VTt,c2,ratio,N):               # 弁の開く位置を力のつり合い（圧力の一致）から求め、物質量（RT=1）を追う
    c1=ratio*c2; pt=P; rows=[]
    for _ in range(N):
        nc=P*c1; prev=pt
        vo=nc/pt if nc/c2>=pt else None    # nc/V=pt となる V。押しきるまでに pt に届かなければ開かない
        if vo:
            pt=(nc+pt*VTt)/(c2+VTt); nc=pt*c2
        vi=nc/P                            # 引き戻しで P に下がる体積（吸気弁が開く）
        rows.append((prev,vo,pt,vi,nc))
    return rows
_vs=[{P0:1.3,V2:.7,VT:4.1,a:3.7},{P0:.83,V2:1.9,VT:2.6,a:6.3}]
_tab=[]
for _s in _vs:
    _r=_pump(_s[P0],_s[VT],_s[V2],_s[a],400)
    for _n in (1,2,7):
        _q,_vo,_pp,_vi=_r[_n-1][:4]; _k=[{**_s,n:_n}]; _x=sp.Float(_q,17); _y=sp.Float(_pp,17)
        _tab+=[('1 開く体積',_vo,P0*V1/_x,_k), ('1 開く体積（V2）',_vo,a*P0*V2/_x,_k), ('2 漸化式',_pp,(VT*_x+a*P0*V2)/(VT+V2),_k),
               ('2 一般項',_pp,a*P0-(a-1)*P0*(VT/(VT+V2))**n,_k), ('3 V_n′',_vi,_y*V2/P0,_k)]
    _tab+=[('3 V_n′の極限',_r[-1][3],V1,[_s]), ('4 上限',_r[-1][2],a*P0,[_s])]
    assert all(x[2]<y[2] for x,y in zip(_r[:15],_r[1:]))                       # 上限に下から近づく
    assert all((P0*V1/V2/_z).subs(_s)>1 for _z in [x[2] for x in _r[:15]])     # p_{n-1}<aP0 の間は押しきる前に開く
    for _f in (.5,.9,.999,1.001,1.1,2):                                        # 開く条件の境目は aP0
        _pt=_f*_s[a]*_s[P0]; _pc=_s[P0]*_s[a]*_s[V2]/np.linspace(_s[a]*_s[V2],_s[V2],20001); assert bool((_pc>=_pt).any())==(_f<1)
_cmp(_tab)
# (5) タンクが上限のときの1往復：p=P0V1/V で V1→V2→V1（弁は開かない）を数値積分
from scipy.integrate import quad
_lim=_pump(1,9,1,5,2000)[-1]; _nc=_lim[4]; assert _ok(_nc,5) and _ok(_lim[3],5)
_W5=-quad(lambda V:5/V,5,1)[0]-quad(lambda V:_nc/V,1,_lim[3])[0]-(5-_lim[3])*1.0
_first=next(i+1 for i,x in enumerate(_pump(1,9,1,5,40)) if x[2]>=4)
assert _first==next(i+1 for i,x in enumerate(res) if x[0]>=4)
assert int(np.ceil(2*.301/(1-2*.477)))==_first                                 # 問題文の対数の値でも同じ回数
for _i,_x in enumerate(_pump(1,9,1,5,20)): assert _ok(res[_i][0],_x[2],1e-4) and _ok(res[_i][1],_x[1],1e-4) and _ok(res[_i][2],_x[3],1e-4)
check(__file__, [('4','回数',_first), ('5','仕事',_W5)])

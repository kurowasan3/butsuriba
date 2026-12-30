# J001-1 検証：流速 v が船の速さ u より大きい川の横断（最小の流され距離と2つの船首方向）
import sympy as sp, numpy as np
u,v,W,b=sp.symbols('u v W beta',positive=True)
# beta: 船首と「上流向きの岸」のなす角．x 下流向き，y 対岸向き
vx=v-u*sp.cos(b); vy=u*sp.sin(b)
X=W*vx/vy
# (1) 最小の流され距離
crit=sp.solve(sp.diff(X,b),b); print('crit beta:',crit)
bc=sp.acos(u/v)
Xmin=sp.simplify(X.subs(b,bc)); print('Xmin =',Xmin)
tmin=sp.simplify((W/vy).subs(b,bc)); print('time at Xmin =',tmin)
# 合成速度と船首の直交
print('dot(vel, heading) at bc =',sp.simplify((vx*(-sp.cos(b))+vy*sp.sin(b)).subs(b,bc)))
# (3) v=2u, L=2W
eq=sp.Eq((X/W).subs(v,2*u),2)
t=sp.symbols('t',positive=True)
sols=sp.solve(sp.Eq((2-(1-t**2)/(1+t**2))/((2*t)/(1+t**2)),2),t); print('tan(b/2)=',sols)
for s in sols:
    bb=2*sp.atan(s); print(' beta=',sp.N(bb*180/sp.pi),' sin=',sp.simplify(sp.sin(bb)),' cos=',sp.simplify(sp.cos(bb)),' time=',sp.simplify(W/(u*sp.sin(bb))))
# (4) 1方向しかない => L=Xmin
uu=sp.solve(sp.Eq(Xmin,2*W),u); print('u for unique heading:',uu)
# 数値で：beta を細かく走査し最小値
un,vn,Wn=1.0,2.0,1.0
bs=np.linspace(0.01,np.pi-0.01,200001); Xs=Wn*(vn-un*np.cos(bs))/(un*np.sin(bs))
print('numeric Xmin',Xs.min(),' formula',np.sqrt(3))
# 上流側に着けないこと：vx>0 for u<v
print('vx min over beta =',(vn-un*np.cos(bs)).min())

# 登録した答えとの照合（採点欄が無いので表で比べる。速度ベクトルの和で対岸に着く点を求め、最小と解は β の走査で探す）
from scipy.optimize import brentq
def _go(b_,u_,v_,W_):                          # (流される距離, 時間, 合成速度, 船首の単位ベクトル)。x 下流、y 対岸
    h_=np.array([[np.cos(b_),np.sin(b_)],[-np.sin(b_),np.cos(b_)]])@np.array([-1.,0.])   # 上流向き (-1,0) を対岸側へ β 回す
    c_=u_*h_+np.array([v_,0.]); t_=W_/c_[1]; return c_[0]*t_,t_,c_,h_
_bs=np.linspace(1.1e-3,np.pi-1e-3,4001)            # 端をずらし、解がちょうど格子点に乗らないようにする
def _min(u_,v_,W_):                            # X が最小になる β
    i=int(np.argmin([_go(b_,u_,v_,W_)[0] for b_ in _bs])); assert 0<i<len(_bs)-1
    g_=lambda b_:_go(b_+1e-4,u_,v_,W_)[0]-_go(b_-1e-4,u_,v_,W_)[0]
    return brentq(g_,_bs[i-1],_bs[i+1],xtol=1e-14)
def _to(L_,u_,v_,W_):                          # 流される距離が L になる β を全部
    f=lambda b_:_go(b_,u_,v_,W_)[0]-L_; y_=[f(b_) for b_ in _bs]
    return [brentq(f,p,q,xtol=1e-14) for p,q,c,d in zip(_bs,_bs[1:],y_,y_[1:]) if c*d<0]
_tex=[]                                        # 名前、計算、答え
for _u,_v,_W,_b in ((1.3,2.9,41.,.7),(2.3,2.7,17.,2.2)):
    _m=_min(_u,_v,_W); _X,_t,_cv,_h=_go(_m,_u,_v,_W)
    _tex+=[('1 X',_go(_b,_u,_v,_W)[0],_W*(_v-_u*np.cos(_b))/(_u*np.sin(_b))),('1 X_min',_X,_W*np.sqrt(_v**2-_u**2)/_u),
           ('1 cosβ',np.cos(_m),_u/_v),('1 所要時間',_t,_W*_v/(_u*np.sqrt(_v**2-_u**2))),
           ('2 合成速度と船首の角 [度]',np.degrees(np.arccos(_cv@_h/np.hypot(*_cv))),90)]
    assert min(_go(b_,_u,_v,_W)[0] for b_ in _bs)>0                             # 真向かい・上流側には着けない
    _r=_to(2*_W,_u,2*_u,_W); assert len(_r)==2                                  # (3) v=2u, X=2W の解はちょうど2つ
    _tex+=[('3 β [度]',np.degrees(_r[1]),90),('3 所要時間（β=90°）',_go(_r[1],_u,2*_u,_W)[1],_W/_u),
           ('3 sinβ',np.sin(_r[0]),3/5),('3 cosβ',np.cos(_r[0]),4/5),('3 所要時間（もう1つ）',_go(_r[0],_u,2*_u,_W)[1],5*_W/(3*_u))]
    _q=brentq(lambda w_:_go(_min(w_,_v,_W),w_,_v,_W)[0]-2*_W,.2*_v,.9*_v,xtol=1e-13); _tex.append(("4 u'",_q,_v/np.sqrt(5)))
    for _f in np.linspace(.05,.99,48):                                          # (4) 船首の向きの数：u' より遅いと 0、速いと 2
        assert len(_to(2*_W,_f*_v,_v,_W))==(0 if _f*_v<_q else 2),_f
    assert len(_to(2*_W,1.3*_v,_v,_W))==1 and len(_to(2*_W,_v,_v,_W))==1         # u'≧v なら1つ（条件 u'<v が要る）
for _n,_p,_a in _tex: assert abs(_p-_a)<=1e-6*abs(_a),(_n,_p,_a)
print('PHY-KIN-007：答えの式・数値',len(_tex),'個と一致')

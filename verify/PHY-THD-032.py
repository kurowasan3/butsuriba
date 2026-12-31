# 改題（2026-12-30）：浮沈子。等温の空気柱と浮力、水中のつり合いの不安定さ、沈む圧力 p1 と浮く圧力 p2
import sympy as sp, numpy as np
from scipy.optimize import brentq
n,R,T,S,p,rho,g,z,m,D=sp.symbols('n R T S p rho g z m D',positive=True)
def ell(pv,zv,v): return v['n']*v['R']*v['T']/(v['S']*(pv+v['rho']*v['g']*zv))
def buoy(pv,zv,v): return v['rho']*v['g']*v['S']*ell(pv,zv,v)
def net_down(pv,zv,v): return v['m']*v['g']-buoy(pv,zv,v)
def surface_margin(pv,v):
    # 水面に浮くときは管内水面の深さ d=m/(ρS)。空気柱がその長さ以上あれば上端が水面から出て浮ける
    d=v['m']/(v['rho']*v['S']); return ell(pv,d,v)-d
def numbers(v):
    zmin=-v['p']/(v['rho']*v['g'])
    ze=brentq(lambda zz:net_down(v['p'],zz,v),zmin+1e-9*abs(zmin)+1e-12,1e9)
    h=1e-6*max(abs(ze),1e-3); K=(net_down(v['p'],ze+h,v)-net_down(v['p'],ze-h,v))/(2*h)
    big=10*v['rho']*v['n']*v['R']*v['T']/v['m']
    p1=brentq(lambda pp:surface_margin(pp,v),-v['rho']*v['g']*v['m']/(v['rho']*v['S'])+1e-12,big)
    p2=brentq(lambda pp:net_down(pp,v['D'],v),-v['rho']*v['g']*v['D']+1e-12,big)
    return ze,K,p1,p2
sets=[{'n':0.004,'R':8.31,'T':290.,'S':1e-4,'rho':1000.,'g':9.8,'m':0.002,'D':0.3,'p':1.0e5,'z':0.07},
      {'n':2.0,'R':1.3,'T':0.8,'S':0.5,'rho':1.7,'g':2.2,'m':0.3,'D':2.5,'p':1.1,'z':0.4}]
res=[numbers(v) for v in sets]
for v,(ze,K,p1,p2) in zip(sets,res):
    assert K>0 and p2<p1             # 下にずれると下向きの力：不安定。浮く圧力は沈む圧力より低い
    assert surface_margin(p1*(1-1e-7),v)>0>surface_margin(p1*(1+1e-7),v)
    assert net_down(p2-1e-7*abs(p2),v['D'],v)<0<net_down(p2+1e-7*abs(p2),v['D'],v)
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sym={'n':n,'R':R,'T':T,'S':S,'rho':rho,'g':g,'m':m,'D':D,'p':p,'z':z}
vals=[{sym[k]:x for k,x in v.items()} for v in sets]
pick=lambda i:(lambda vv:res[vals.index(vv)][i])
raw=lambda vv:sets[vals.index(vv)]
check(__file__,[('1','ℓ',lambda vv:ell(raw(vv)['p'],raw(vv)['z'],raw(vv))),('1','浮力',lambda vv:buoy(raw(vv)['p'],raw(vv)['z'],raw(vv))),
 ('2','z_e',pick(0)),('3','K',pick(1)),('4','p_1',pick(2)),('5','p_2',pick(3))],vals=vals,tol=1e-6)

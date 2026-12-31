# PHY-ENG-018: 気温の変化でおもりを持ち上げる装置。状態を順にたどり，仕事・熱を数値で求める
import sympy as sp, numpy as np, sys, pathlib
from scipy.optimize import minimize_scalar
def cycle(n,R,T1,T2,p0,S,m,g):
    V1=n*R*T1/p0; p1=p0+m*g/S; Ta=p1*V1/(n*R)
    if Ta>=T2: return dict(Ta=Ta,dh=0,W=0,Q=0)
    V2=n*R*T2/p1
    W=m*g*(V2-V1)/S
    Qin=1.5*n*R*(Ta-T1)+2.5*n*R*(T2-Ta)
    # 放出: C→(定積で p0 まで)→(定圧で V1 まで)
    Tb=p0*V2/(n*R); Qout=1.5*n*R*(T2-Tb)+2.5*n*R*(Tb-T1)
    assert abs(Qin-Qout-W)<1e-9*Qin   # 第1法則で閉じる
    return dict(Ta=Ta,dh=(V2-V1)/S,W=W,Q=Qin)
n,R,T1,T2,p0,S,m,g=sp.symbols('n R T_1 T_2 p_0 S m g',positive=True)
vals=[dict(n=1.3,R=8.31,T_1=280.,T_2=330.,p_0=1.0e5,S=0.02,m=20.,g=9.8),dict(n=0.7,R=8.31,T_1=200.,T_2=290.,p_0=600.,S=0.5,m=6.,g=3.7)]
fs=lambda key: (lambda v: cycle(v['n'],v['R'],v['T_1'],v['T_2'],v['p_0'],v['S'],v['m'],v['g'])[key])
def mopt(v):
    r=minimize_scalar(lambda mm:-cycle(v['n'],v['R'],v['T_1'],v['T_2'],v['p_0'],v['S'],mm,v['g'])['W'],bounds=(1e-9,v['p_0']*v['S']*(v['T_2']-v['T_1'])/(v['g']*v['T_1'])),method='bounded',options={'xatol':1e-10})
    return r.x
Wmax=lambda v: cycle(v['n'],v['R'],v['T_1'],v['T_2'],v['p_0'],v['S'],mopt(v),v['g'])['W']
mlim=lambda v: __import__('scipy.optimize',fromlist=['brentq']).brentq(lambda mm: cycle(v['n'],v['R'],v['T_1'],v['T_2'],v['p_0'],v['S'],mm,v['g'])['Ta']-v['T_2'],1e-9,1e9)
# 火星
mars=dict(n=1.0,R=8.3,T_1=196.,T_2=256.,p_0=600.,S=0.1,g=3.7)
mo=mopt(mars); c=cycle(1.0,8.3,196.,256.,600.,0.1,mo,3.7)
print('W=',c['W'],'eta=',c['W']/c['Q'])
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
exact=[('1','T_a',fs('Ta')),('1','m の上限',mlim),('2','上がる高さ',fs('dh')),('2','W',fs('W')),('3','m',mopt),('3','W',Wmax)]
rounded=[('4','W',c['W']),('4','η',c['W']/c['Q']),('5','η_C',1-196/256)]
check(__file__,exact,vals=vals,tol=1e-5,skip={(a,b):'丸めた数値なので下で比べる' for a,b,_ in rounded})
check(__file__,rounded,tol=2e-2,skip={(a,b):'上で比べた' for a,b,_ in exact})

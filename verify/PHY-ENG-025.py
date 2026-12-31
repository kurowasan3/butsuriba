# PHY-ENG-025: ホースとノズル。P 一定で v を数値で解き，F を n について数値最大化する
import numpy as np, sys, pathlib
from scipy.optimize import brentq, minimize_scalar
def state(rho,A,c,P,n):
    v=brentq(lambda v: rho*A*v*(n*v)**2/2 + c*rho*v**2/2*A*v - P, 1e-9, 1e4)
    return v, rho*A*v*(n*v)
def best(rho,A,c,P):
    r=minimize_scalar(lambda n:-state(rho,A,c,P,n)[1],bounds=(1.0001,200),method='bounded',options={'xatol':1e-11})
    n=r.x; v,F=state(rho,A,c,P,n); loss=c*rho*v**3*A/2/P
    return n,F,loss
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
sets=[dict(rho=1000.,A=3.1e-4,c=12.,v=2.3,n=4.0,P=300.),dict(rho=1000.,A=7e-4,c=30.,v=1.1,n=7.0,P=500.)]
Pof=lambda s: s['rho']*s['A']*s['v']*(s['n']*s['v'])**2/2+s['c']*s['rho']*s['v']**3*s['A']/2
exact=[('1','u',lambda s:s['n']*s['v']),('1','P',Pof),('2','F',lambda s:s['rho']*s['A']*s['v']*s['n']*s['v']),
       ('3','n',lambda s:best(s['rho'],s['A'],s['c'],s['P'])[0]),('3','Fの最大値',lambda s:best(s['rho'],s['A'],s['c'],s['P'])[1]),('3','割合',lambda s:best(s['rho'],s['A'],s['c'],s['P'])[2])]
check(__file__,exact,vals=sets,tol=1e-5,skip={('4','n'):'下で比べる',('4','出口の内径'):'下で比べる',('5','比'):'下で比べる'})
c4=0.020*12/0.020; A4=np.pi*0.01**2
n4=best(1000.,A4,c4,300.)[0]; dia=2.0/np.sqrt(n4)
ratio=best(1000.,A4,2*c4,300.)[1]/best(1000.,A4,c4,300.)[1]
check(__file__,[('4','n',n4),('4','出口の内径',dia),('5','比',ratio)],tol=5e-3,skip={(a,b):'上で比べた' for a,b,_ in exact})

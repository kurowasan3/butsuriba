# PHY-MOM-048: プロペラの運動量理論。T=D を数値で解き，仕事率は機体系の運動エネルギー流から計算
import numpy as np, sympy as sp, sys, pathlib
from scipy.optimize import brentq
def solve_u(rho,A,v,T): return brentq(lambda u: rho*A*(v+u/2)*u-T,0,1e4)
def power_body(rho,A,v,u):   # 機体とともに動く観測者：空気の運動エネルギーの増加の割合
    mdot=rho*A*(v+u/2); return 0.5*mdot*((v+u)**2-v**2)
sets=[dict(ρ=1.2,A=0.8,v=7.0,T=25.0),dict(ρ=1.1,A=3.0,v=15.0,T=60.0)]
for s in sets: s['u']=solve_u(s['ρ'],s['A'],s['v'],s['T'])
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from anscheck import check
exact=[('1','質量',lambda s:s['ρ']*s['A']*(s['v']+s['u']/2)),('1','T',lambda s:s['T']),('1','u',lambda s:solve_u(s['ρ'],s['A'],s['v'],s['T'])),
 ('2','P',lambda s:power_body(s['ρ'],s['A'],s['v'],s['u'])),('2','η',lambda s:s['T']*s['v']/power_body(s['ρ'],s['A'],s['v'],s['u'])),
 ('5','P',lambda s:power_body(s['ρ'],s['A'],1e-9,solve_u(s['ρ'],s['A'],1e-9,s['T'])))]
check(__file__,exact,vals=sets,tol=1e-6,skip={(a,b):'下' for a,b in [('3','u'),('3','P'),('3','η'),('4','電池の質量'),('4','出力')]})
u3=solve_u(1.2,1.25,9.0,30.0); P3=power_body(1.2,1.25,9.0,u3); eta=30*9/P3
mass=P3*12/250; out=P3+P3*12/12
check(__file__,[('3','u',u3),('3','P',P3),('3','η',eta),('4','電池の質量',mass),('4','出力',out)],tol=3e-2,skip={(a,b):'上で比べた' for a,b,_ in exact})

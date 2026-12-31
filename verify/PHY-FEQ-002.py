# 板 P（2M）・板 Q（M）・箱 R（M）を重ね、Q を力 F で引く。接触面ごとに「固着／滑り」の8通りを全部試し、
# 矛盾のない組（固着面の静止摩擦力 ≤ μN、滑り面の相対加速度が仮定の向き）を選んで加速度を出す（解説の式は使わない）
import itertools, sympy as sp
def normals(M,g): return {'RQ':M*g,'QP':2*M*g,'Pf':4*M*g}
def motion(F,mu,mup,M=1.0,g=1.0):
    N=normals(M,g); mass={'P':2*M,'Q':M,'R':M}
    sols=[]
    for st in itertools.product([0,1],repeat=3):      # stick? for (Pf, QP, RQ)
        a=sp.symbols('aP aQ aR'); fPf,fQP,fRQ=sp.symbols('fPf fQP fRQ')   # f: 下の物体が上の物体に及ぼす摩擦力（前向き正）
        eqs=[]; un=[*a]
        # P: from floor fPf, from Q: -fQP ; Q: F + fQP - fRQ ; R: fRQ
        # sliding: upper faster than lower → friction on upper = -mu N
        if st[0]: eqs.append(sp.Eq(a[0],0)); un.append(fPf)
        else: fPf_v=-mup*N['Pf']
        if st[1]: eqs.append(sp.Eq(a[1],a[0])); un.append(fQP)
        else: fQP_v=-mu*N['QP']
        if st[2]: eqs.append(sp.Eq(a[2],a[1])); un.append(fRQ)
        else: fRQ_v=mu*N['RQ']      # Q が R より速い → R には前向き
        sub={}
        if not st[0]: sub[fPf]=fPf_v
        if not st[1]: sub[fQP]=fQP_v
        if not st[2]: sub[fRQ]=fRQ_v
        eqs+= [sp.Eq(mass['P']*a[0],(fPf-fQP).subs(sub)),sp.Eq(mass['Q']*a[1],(F+fQP-fRQ).subs(sub)),sp.Eq(mass['R']*a[2],fRQ.subs(sub))]
        s=sp.solve(eqs,un,dict=True)
        if not s: continue
        s=s[0]; v={k:float(s.get(k,sub.get(k,0))) for k in [*a,fPf,fQP,fRQ]}
        ok=True; e=1e-12
        if st[0]: ok&=abs(v[fPf])<=mup*N['Pf']+e and v[a[0]]>=-e
        else: ok&=v[a[0]]>e
        if st[1]: ok&=abs(v[fQP])<=mu*N['QP']+e
        else: ok&=v[a[1]]-v[a[0]]>e
        if st[2]: ok&=abs(v[fRQ])<=mu*N['RQ']+e
        else: ok&=v[a[1]]-v[a[2]]>e
        if ok: sols.append((st,v[a[0]],v[a[1]],v[a[2]]))
    return sols
def onset(mu,mup,M=1.0,g=1.0):          # ゆっくり増やすとき：Q を含む動く組ごとの「境の面の最大摩擦力の和」の最小
    N=normals(M,g); best=None
    for S in [{'Q'},{'Q','R'},{'Q','P'},{'Q','P','R'}]:
        cap=(mu*N['RQ'] if ('R' in S)!=('Q' in S) else 0)+(mu*N['QP'] if ('Q' in S)!=('P' in S) else 0)+(mup*N['Pf'] if 'P' in S else 0)
        if best is None or cap<best[0]-1e-12: best=(cap,S)
    return best
for mu,mup in [(0.6,0.4),(0.6,0.2)]:
    c,S=onset(mu,mup); print('onset',mu,mup,c,S)
    assert (S=={'Q','R'} and abs(c-2*mu)<1e-12) if mup>mu/2 else (S=={'Q','P','R'} and abs(c-4*mup)<1e-12)
mu=0.5; mup=mu/4
for Fk in [1.5,2.5,2.99,3.01,3.5,3.99,4.01,5,7]:
    s=motion(Fk*mu,mu,mup); assert len(s)==1,(Fk,s); print(Fk,s)
# 一体で動く範囲の上限、R が滑り始める F（二分法）
from scipy.optimize import brentq
together=lambda F:1.0 if motion(F,mu,mup)[0][0]==(0,1,1) else -1.0
up=brentq(lambda F:together(F),1.01*mu,10*mu,xtol=1e-10)/mu; print('together upto',up)
assert abs(up-3)<1e-6
Rslip=brentq(lambda F:1.0 if motion(F,mu,mup)[0][0][2]==1 else -1.0,3.01*mu,10*mu,xtol=1e-10)/mu; print('R slips at',Rslip)

import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
sets=[dict(M=1.3,g=9.8,mu=0.4,F=2.0*0.4*1.3*9.8),dict(M=0.7,g=9.8,mu=0.25,F=2.7*0.25*0.7*9.8)]
def acc(s,i,F=None):
    F=s['F'] if F is None else F; r=motion(F,s['mu'],s['mu']/4,s['M'],s['g']); assert len(r)==1; return r[0][1+i]
def nf(key): return lambda s: normals(s['M'],s['g'])[key]
def rs(s): return brentq(lambda F:1.0 if motion(F,s['mu'],s['mu']/4,s['M'],s['g'])[0][0][2]==1 else -1.0,3.01*s['mu']*s['M']*s['g'],10*s['mu']*s['M']*s['g'],xtol=1e-12)
F5=lambda s:5*s['mu']*s['M']*s['g']
check(__file__,[('1','R と Q の間',nf('RQ')),('1','Q と P の間',nf('QP')),('1','P と床の間',nf('Pf')),
  ('3','a',lambda s:acc(s,0)),('4','R が滑り始める F',rs),
  ('5','a_P',lambda s:acc(s,0,F5(s))),('5','a_Q',lambda s:acc(s,1,F5(s))),('5','a_R',lambda s:acc(s,2,F5(s)))],vals=sets,tol=1e-7)

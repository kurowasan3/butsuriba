# J132-1 検証：結合した2つのコイルの直列接続（和動・差動）と共振周波数による相互インダクタンスの測定
import sympy as sp, numpy as np
mu,S,l,N1,N2,I1,I2,L1,L2,M,C,fp,fm=sp.symbols('mu S l N1 N2 I1 I2 L1 L2 M C f_p f_m',positive=True)
# (1) 鉄心：磁束 Phi = mu S (N1 I1 + N2 I2)/l
Phi=mu*S*(N1*I1+N2*I2)/l
L1e=sp.diff(N1*Phi,I1); L2e=sp.diff(N2*Phi,I2); Me=sp.diff(N1*Phi,I2)
print('(1)',L1e,L2e,Me,' M^2-L1L2=',sp.simplify(Me**2-L1e*L2e))
Lp=sp.factor(L1e+L2e+2*Me); Lm=sp.factor(L1e+L2e-2*Me); print('   L+=',Lp,' L-=',Lm)
# 磁気エネルギー B^2/(2mu)*S l と一致するか（和動，I1=I2=I）
I=sp.symbols('I'); Bf=mu*(N1+N2)*I/l
print('   energy check:',sp.simplify(sp.Rational(1,2)*Lp*I**2-Bf**2/(2*mu)*S*l))
# (2) U>=0 条件：判別式
U=sp.Rational(1,2)*L1*I1**2+sp.Rational(1,2)*L2*I2**2+M*I1*I2
x=sp.symbols('x',real=True)
q=sp.expand(U.subs({I1:x*I2})/I2**2)
print('(2) discriminant:',sp.factor(sp.discriminant(q,x)))
# (3)
Lpv=1/(4*sp.pi**2*fp**2*C); Lmv=1/(4*sp.pi**2*fm**2*C)
Mv=sp.simplify((Lpv-Lmv)/4); print('(3) M=',Mv)
kk=sp.simplify(((Lpv-Lmv)/4)/((Lpv+Lmv)/4)); print('    k (L1=L2)=',kk)
num={C:1e-6,fp:500,fm:1000}
print('    L+=',float(Lpv.subs(num)),' L-=',float(Lmv.subs(num)),' M=',float(Mv.subs(num)),' L1=',float(((Lpv+Lmv)/4).subs(num)),' k=',float(kk.subs(num)))
# (4) コイル2短絡：定常交流で jw(L2 I2 + M I1)=0 -> Leff = L1 - M^2/L2
L1v=(Lpv+Lmv)/4; Leff=sp.simplify(L1v-Mv**2/L1v)
fs=sp.simplify(1/(2*sp.pi*sp.sqrt(Leff*C)))
print('(4) fs=',fs,' num=',float(fs.subs(num)))
# 数値での別法：2x2の回路方程式の行列から共振（虚部0）を探す
Ln=float(L1v.subs(num)); Mn=float(Mv.subs(num)); Cn=1e-6
for f in [float(fs.subs(num))]:
    wv=2*np.pi*f
    # 1次側から見たインピーダンス Z = jwL1 + 1/(jwC) - (jwM)^2/(jwL2)
    Z=1j*wv*Ln+1/(1j*wv*Cn)-(1j*wv*Mn)**2/(1j*wv*Ln)
    print('   Z at fs =',Z)
# 和動の共振の数値確認
wv=2*np.pi*500; print('   Z+ at 500Hz=',1j*wv*(2*Ln+2*Mn)+1/(1j*wv*Cn))
wv=2*np.pi*1000; print('   Z- at 1000Hz=',1j*wv*(2*Ln-2*Mn)+1/(1j*wv*Cn))

# 登録した答えとの照合
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
from anscheck import check
_ok=lambda a,b,t=1e-6: abs(float(a)-float(b))<=t*abs(float(b))+1e-12
_r2=lambda x: float(f'{float(x):.1e}')      # 有効数字2桁に丸める
_vals=[{mu:1.3,S:.7,l:2.1,N1:3.2,N2:1.9,C:.6,fp:1.1,fm:2.3}, {mu:.4,S:1.9,l:.8,N1:2.3,N2:5.1,C:1.7,fp:.7,fm:.95}]
_W=sp.symbols('_W',positive=True)          # (4) ω^2：2つのコイルの回路方程式の行列式 = 0
_W4=sp.solve(sp.Eq((_W*L1v-1/C)*L1v-_W*Mv**2,0),_W)[0]; _f4=sp.sqrt(_W4)/(2*sp.pi)
check(__file__, [('1','L_1',L1e), ('1','L_2',L2e), ('1','M',Me), ('3','L_1の数値',_r2(L1v.subs(num))), ('3','Mの数値',_r2(Mv.subs(num))),
                 ('3','κの数値',_r2(kk.subs(num))), ('4','f_sの数値',_r2(_f4.subs(num)))], vals=_vals)
_tex=[('L+',Lp,mu*(N1+N2)**2*S/l), ('L-',Lm,mu*(N1-N2)**2*S/l), ('M',Mv,(fm**2-fp**2)/(16*sp.pi**2*C*fp**2*fm**2)),
      ('kappa',kk,(fm**2-fp**2)/(fm**2+fp**2)), ('fs',_f4,sp.sqrt(fp**2+fm**2))]
for _n,_c,_f in _tex:                    # 記述欄の式（名前、計算、答え）
    for _s in _vals: assert _ok(sp.sympify(_f).subs(_s),sp.sympify(_c).subs(_s)), _n
assert abs(Z)<1e-9 and _ok(fs.subs(num),_f4.subs(num))

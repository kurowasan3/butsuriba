# 2物体の間にばねの力（いつも逆向きで同じ大きさ）がはたらくとして衝突を追う
mA,mB,xA,xB,vA,vB,k,dt=3.0,1.0,0.0,0.0,4.0,0.0,1.85e4,1e-7;JA=JB=t=0.0
while True:
    f=k*max(xA-xB,0.0)
    if t>0 and f==0: break
    vA-=f/mA*dt;vB+=f/mB*dt;JA-=f*dt;JB+=f*dt;xA+=vA*dt;xB+=vB*dt;t+=dt
print(vA,vB,JA,JB,'接触時間',t,'平均の力',JB/t);assert abs(vA-2)<1e-2 and abs(vB-6)<1e-2 and abs(JA+6)<2e-2 and abs(JB-6)<2e-2
assert abs(6/0.020-300)<1e-9

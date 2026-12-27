# 電池から電荷を少しずつ送り、全体の電圧が 12 V になるまで追う。中間の部分は電気量の和を 0 に保つ
C=3.0;out=0.0;top1=bot1=top2=bot2=0.0;dq=1e-4
while (top1-bot1)/2/C+(top2-bot2)/2/C<12:
    top1+=dq;out+=dq;bot2-=dq        # 電池が動かす
    bot1-=dq;top2+=dq                # 中間の部分の中で移る
print(out,bot1+top2,top1/C,out/12);assert abs(out-18)<1e-3 and bot1+top2==0 and abs(top1/C-6)<1e-3 and abs(out/12-1.5)<1e-3

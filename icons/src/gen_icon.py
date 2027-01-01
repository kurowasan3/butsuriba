# ぶつりば のアイコン（振り子）の SVG を作る。python3 icons/src/gen_icon.py で icons/src/*.svg を作り直す
#   単振り子のストロボ写真：等しい時間ごとのおもりの位置。θ(t) = θ₀ cos ωt なので、
#   端（速さ 0）の近くでは間隔が狭く、真下（速さ最大）では広い。最後（端）のおもりだけオレンジ
import math, os
# 配色：背景（アプリのテーマ色のすみれ色の濃い色 #2a1b4d。v0.10.1 で紺から変えた）・線とおもりの残像（明るい藤色）・おもり（黄）
BG, INK, ACC = '#2a1b4d', '#d6c8ff', '#ffc93c'
HERE = os.path.dirname(os.path.abspath(__file__))
def make(n=5, th0=36, L=620, px=512, py=140, r=58, rlast=104, scale=1.0, ghosts=True, arc=True, rod=22, comment=''):
    S = lambda x, y: (512 + (x - 512) * scale, 512 + (y - 512) * scale)
    pos = lambda th: (px + L * math.sin(math.radians(th)), py + L * math.cos(math.radians(th)))
    ths = [th0 * math.cos(math.pi * k / (n - 1)) for k in range(n)]      # 半周期を等しい時間で n 等分
    P = S(px, py)
    out = []
    if arc:
        a0, a1 = pos(th0 + 6), pos(-th0 - 6)
        A0, A1 = S(*a0), S(*a1)
        out.append(f'  <path d="M{A0[0]:.1f} {A0[1]:.1f} A {L*scale:.1f} {L*scale:.1f} 0 0 1 {A1[0]:.1f} {A1[1]:.1f}" fill="none" stroke="{INK}" stroke-opacity="0.35" stroke-width="{12*scale:.1f}" stroke-dasharray="{4*scale:.1f} {30*scale:.1f}" stroke-linecap="round"/>')
    if ghosts:
        for k, th in enumerate(ths[:-1]):
            X, Y = S(*pos(th)); op = 0.25 + 0.4 * k / (n - 2)
            out.append(f'  <circle cx="{X:.1f}" cy="{Y:.1f}" r="{r*scale:.1f}" fill="{INK}" fill-opacity="{op:.2f}"/>')
    X, Y = S(*pos(ths[-1]))
    out.append(f'  <line x1="{P[0]:.1f}" y1="{P[1]:.1f}" x2="{X:.1f}" y2="{Y:.1f}" stroke="{INK}" stroke-width="{rod*scale:.1f}" stroke-linecap="round"/>')
    out.append(f'  <circle cx="{X:.1f}" cy="{Y:.1f}" r="{rlast*scale:.1f}" fill="{ACC}"/>')
    C0, C1 = S(px - 150, py - 18), S(px + 150, py - 18)
    out.append(f'  <line x1="{C0[0]:.1f}" y1="{C0[1]:.1f}" x2="{C1[0]:.1f}" y2="{C1[1]:.1f}" stroke="{INK}" stroke-width="{26*scale:.1f}" stroke-linecap="round"/>')
    out.append(f'  <circle cx="{P[0]:.1f}" cy="{P[1]:.1f}" r="{22*scale:.1f}" fill="{INK}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">\n'
            '  <!-- ぶつりば のアイコン（v0.7.3 で作り直し）：単振り子のストロボ写真。等しい時間ごとのおもりの位置（θ = θ₀ cos ωt）で、\n'
            '       端の近くは間隔が狭く、真下では広い。点線はおもりの通り道（円弧）。配色はすみれ色の濃い背景・藤色の線・黄のおもり（v0.10.1）。\n'
            '       生成：icons/src/gen_icon.py -->\n' + comment +
            f'  <rect width="1024" height="1024" fill="{BG}"/>\n' + '\n'.join(out) + '\n</svg>\n')
if __name__ == '__main__':
    v = {'icon': make(),
         'icon-maskable': make(scale=0.8, comment='  <!-- maskable 用：絵を 0.8 倍にして、中心から半径 400 以内（安全域）に収める -->\n'),
         'icon-small': make(n=3, r=95, rlast=140, rod=46, arc=False, L=560, py=170, th0=36, comment='  <!-- 小さい表示（favicon）用：おもりを3つ（両端と真下）にして大きく、点線を省く -->\n')}
    for k, s in v.items(): open(os.path.join(HERE, f'{k}.svg'), 'w').write(s)

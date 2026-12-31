// 光学の描画（時間によらない）
import { arrow, line, text, fmt } from './draw.js';
import { refract } from '../models/optics/refraction.js';
import { XMAX } from '../models/optics/double-slit.js';
import { WEDGE_W as WEDGE } from '../models/optics/thinfilm.js';
export const FILE_VERSION = '0.7.2';

// 波長 [nm] → 見た目の色（おおよそ）
export function waveColor(nm) {
  let r = 0, g = 0, b = 0;
  if (nm < 440) { r = (440 - nm) / 60; b = 1; } else if (nm < 490) { g = (nm - 440) / 50; b = 1; } else if (nm < 510) { g = 1; b = (510 - nm) / 20; }
  else if (nm < 580) { r = (nm - 510) / 70; g = 1; } else if (nm < 645) { r = 1; g = (645 - nm) / 65; } else r = 1;
  return `rgb(${Math.round(255 * r)},${Math.round(255 * g)},${Math.round(255 * b)})`;
}

export const OPTICS = {
  'optics.refraction': {
    bounds() { return { xmin: -1.2, xmax: 1.2, ymin: -1, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C) {
      ctx.fillStyle = C.accent; ctx.globalAlpha = 0.04 + 0.06 * (p.n1 - 1); ctx.fillRect(V.X(-1.2), V.Y(1), 2.4 * V.s, V.s); ctx.globalAlpha = 0.04 + 0.06 * (p.n2 - 1); ctx.fillRect(V.X(-1.2), V.Y(0), 2.4 * V.s, V.s); ctx.globalAlpha = 1;
      line(ctx, [[V.X(-1.2), V.Y(0)], [V.X(1.2), V.Y(0)]], C.ink2, { width: 1.5 });
      line(ctx, [[V.X(0), V.Y(0.95)], [V.X(0), V.Y(-0.95)]], C.ink3, { width: 1, dash: [4, 4] });
      text(ctx, `媒質1  n₁ = ${fmt(p.n1)}`, 10, 18, C.ink2); text(ctx, `媒質2  n₂ = ${fmt(p.n2)}`, 10, V.H - 10, C.ink2);
      const t1 = p.theta1, L = 0.95, red = '#e0443a';
      arrow(ctx, V.X(-L * Math.sin(t1)), V.Y(L * Math.cos(t1)), V.X(0), V.Y(0), red, { width: 2.4 });
      const th2 = refract(p.n1, p.n2, t1);
      const rAlpha = th2 == null ? 1 : 0.35;
      ctx.globalAlpha = rAlpha; arrow(ctx, V.X(0), V.Y(0), V.X(L * Math.sin(t1)), V.Y(L * Math.cos(t1)), red, { width: 2.4, label: th2 == null ? '全反射' : '反射', font: '12px sans-serif' }); ctx.globalAlpha = 1;
      if (th2 != null) arrow(ctx, V.X(0), V.Y(0), V.X(L * Math.sin(th2)), V.Y(-L * Math.cos(th2)), red, { width: 2.4, label: '屈折', font: '12px sans-serif' });
      ctx.save(); ctx.strokeStyle = C.ink2; ctx.beginPath(); ctx.arc(V.X(0), V.Y(0), 0.28 * V.s, -Math.PI / 2 - t1, -Math.PI / 2); ctx.stroke();
      if (th2 != null) { ctx.beginPath(); ctx.arc(V.X(0), V.Y(0), 0.28 * V.s, Math.PI / 2 - th2, Math.PI / 2); ctx.stroke(); } ctx.restore();
      text(ctx, `θ₁ = ${fmt(s.th1)}°`, V.X(-0.33), V.Y(0.35), C.ink, { align: 'center' });
      if (th2 != null) text(ctx, `θ₂ = ${fmt(s.th2)}°`, V.X(0.33), V.Y(-0.38), C.ink, { align: 'center' });
    },
  },
  'optics.lens': {
    bounds(p) { const b = Math.abs(p.f) * 3.2; return { xmin: -Math.max(p.a, 2 * Math.abs(p.f)) - 0.4, xmax: Math.max(b, 2), ymin: -1.4 * Math.max(p.h, 0.3) * 2, ymax: 1.4 * Math.max(p.h, 0.3) * 2 }; },
    draw(ctx, V, s, p, tr, C) {
      const b = V.b, f = p.f, H = (b.ymax - b.ymin) * 0.42, red = '#e0443a';
      line(ctx, [[V.X(b.xmin), V.Y(0)], [V.X(b.xmax), V.Y(0)]], C.ink3, { width: 1 });
      // レンズ（凸は両端が外向き、凹は内向きの矢じり）
      line(ctx, [[V.X(0), V.Y(-H)], [V.X(0), V.Y(H)]], C.accent, { width: 3 });
      // 凸レンズ：両端が外向きの矢じり、凹レンズ：内向き
      for (const sg of [1, -1]) { const y = V.Y(sg * H), d = f > 0 ? sg * 8 : -sg * 8; line(ctx, [[V.X(0) - 8, y + d], [V.X(0), y], [V.X(0) + 8, y + d]], C.accent, { width: 2 }); }
      for (const x of [f, -f]) { ctx.beginPath(); ctx.arc(V.X(x), V.Y(0), 3.5, 0, 2 * Math.PI); ctx.fillStyle = C.ink; ctx.fill(); }
      text(ctx, 'F', V.X(Math.abs(f)), V.Y(0) + 16, C.ink, { align: 'center' }); text(ctx, 'F', V.X(-Math.abs(f)), V.Y(0) + 16, C.ink, { align: 'center' });
      arrow(ctx, V.X(-p.a), V.Y(0), V.X(-p.a), V.Y(p.h), C.ink, { width: 2.6, label: '物体', font: '12px sans-serif' });
      const bi = s.b, top = [-p.a, p.h];
      const clipLine = (pts, col, dash) => { ctx.save(); ctx.beginPath(); ctx.rect(0, 0, V.W, V.H); ctx.clip(); line(ctx, pts.map(([x, y]) => [V.X(x), V.Y(y)]), col, { width: 1.4, dash }); ctx.restore(); };
      const far = b.xmax + 50;
      // 光線1：光軸に平行 → 焦点を通る（凸）／焦点から出たように広がる（凹）
      const yAt = (x0, y0, x1, y1, x) => y0 + (y1 - y0) * (x - x0) / (x1 - x0);
      clipLine([top, [0, p.h], [far, yAt(0, p.h, f, 0, far)]], red);
      // 光線2：レンズの中心を通って直進
      clipLine([top, [far, yAt(top[0], top[1], 0, 0, far)]], red);
      if (Number.isFinite(bi)) {
        const h2 = s.h2;
        if (bi < 0) {   // 虚像：光線を逆にのばす
          clipLine([[0, p.h], [bi, h2]], red, [4, 4]); clipLine([[0, 0], [bi, h2]], red, [4, 4]);
        }
        arrow(ctx, V.X(bi), V.Y(0), V.X(bi), V.Y(h2), bi > 0 ? C.force : C.comp, { width: 2.6, dash: bi > 0 ? null : [5, 4], label: bi > 0 ? '実像' : '虚像', font: '12px sans-serif' });
      }
      text(ctx, Number.isFinite(bi) ? `b = ${fmt(bi)} m　倍率 ${fmt(s.m)}　${bi > 0 ? '倒立の実像' : '正立の虚像'}` : '像はできない（平行光線）', 10, 18, C.ink2);
    },
  },
  'optics.double-slit': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, col = waveColor(p.lambda);
      // 左：装置の模式図、右：スクリーンに映る縞（実際の明るさ）
      const sx = W * 0.12, slitX = W * 0.3, scrX = W * 0.62;
      ctx.fillStyle = col; ctx.globalAlpha = 0.8; ctx.fillRect(sx - 6, H / 2 - 6, 12, 12); ctx.globalAlpha = 1;
      line(ctx, [[slitX, 20], [slitX, H / 2 - 14]], C.ink, { width: 3 }); line(ctx, [[slitX, H / 2 - 6], [slitX, H / 2 + 6]], C.ink, { width: 3 }); line(ctx, [[slitX, H / 2 + 14], [slitX, H - 20]], C.ink, { width: 3 });
      text(ctx, `d = ${fmt(p.d)} mm`, slitX + 6, H / 2 - 22, C.ink2, { font: '11px sans-serif' });
      line(ctx, [[scrX, 20], [scrX, H - 20]], C.ink2, { width: 2 });
      arrow(ctx, slitX, H - 30, scrX, H - 30, C.ink3, { width: 1, label: '' }); text(ctx, `L = ${fmt(p.L)} m`, (slitX + scrX) / 2, H - 36, C.ink2, { align: 'center', font: '11px sans-serif' });
      const x0 = scrX + 14, w = W - x0 - 10;
      for (let j = 0; j < H - 40; j++) {
        const xmm = XMAX - 2 * XMAX * j / (H - 41), I = model.intensity(p, xmm);
        ctx.fillStyle = col; ctx.globalAlpha = I; ctx.fillRect(x0, 20 + j, w, 1.2);
      }
      ctx.globalAlpha = 1;
      text(ctx, `明線の間隔 Δx = Lλ/d = ${fmt(s.dx)} mm`, 10, 16, C.ink2);
      text(ctx, `±${XMAX} mm`, x0 + w / 2, H - 6, C.ink3, { align: 'center', font: '10px sans-serif' });
    },
  },
  'optics.grating': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model, t) {
      const W = V.W, H = V.H, col = waveColor(p.lambda), sn = model.snapshot(p), thMax = model.thMax(p) * Math.PI / 180;
      const gx = Math.max(56, W * 0.2), cy = (H + 40) / 2, gh = Math.min(H - 70, 170);
      const R = Math.max(40, Math.min(W - gx - 30, ((H - 40) / 2 - 8) / Math.sin(thMax)));   // 円弧のスクリーンが画面に収まる半径
      // 入ってくる平面波（波面が右へ進む）
      const lamPx = 14, ph = (t * 1.0) % 1;
      ctx.save(); ctx.strokeStyle = col; ctx.globalAlpha = 0.7; ctx.lineWidth = 1.5;
      for (let x = gx - lamPx * (1 - ph); x > 8; x -= lamPx) { ctx.beginPath(); ctx.moveTo(x, cy - gh / 2); ctx.lineTo(x, cy + gh / 2); ctx.stroke(); }
      ctx.restore();
      // 格子（N 本のすき間）
      const n = p.N, pitch = Math.min(12, gh / (n + 1)), open = Math.max(2, pitch * Math.min(1, p.a / p.d) * 0.8);
      line(ctx, [[gx, cy - gh / 2 - 6], [gx, cy + gh / 2 + 6]], C.ink, { width: 3 });
      for (let i = 0; i < n; i++) { const y = cy + (i - (n - 1) / 2) * pitch; ctx.clearRect(gx - 3, y - open / 2, 6, open); }
      // スクリーン（格子を中心とする円弧。回折角 θ の向きの明るさ）
      const seg = 240;
      for (let i = 0; i < seg; i++) {
        const a0 = -thMax + 2 * thMax * i / seg, a1 = a0 + 2 * thMax / seg, am = (a0 + a1) / 2;
        ctx.beginPath(); ctx.arc(gx, cy, R, -a1, -a0); ctx.strokeStyle = col; ctx.globalAlpha = Math.min(1, model.intensity(p, am) * 1.0); ctx.lineWidth = 14; ctx.stroke();
      }
      ctx.globalAlpha = 1;
      ctx.beginPath(); ctx.arc(gx, cy, R + 9, -thMax, thMax); ctx.strokeStyle = C.ink3; ctx.lineWidth = 1; ctx.stroke();
      // 回折光（主極大の向き）と、進む波の山
      for (const o of model.orders(p)) {
        if (o.missing) continue;
        const a = o.th * Math.PI / 180; if (Math.abs(a) > thMax) continue;
        const ux = Math.cos(a), uy = -Math.sin(a), br = Math.max(0.15, o.env);
        ctx.save(); ctx.globalAlpha = 0.25 + 0.6 * br; line(ctx, [[gx, cy], [gx + ux * (R - 8), cy + uy * (R - 8)]], col, { width: 1.5 });
        for (let r = lamPx * ph; r < R - 10; r += lamPx) line(ctx, [[gx + ux * r - uy * 4, cy + uy * r + ux * 4], [gx + ux * r + uy * 4, cy + uy * r - ux * 4]], col, { width: 1.6 });
        ctx.restore();
        text(ctx, `${o.m}`, gx + ux * (R + 18), Math.max(50, Math.min(H - 4, cy + uy * (R + 18) + 4)), C.ink2, { align: 'center', font: '11px -apple-system, sans-serif' });
      }
      const ms = model.measures(p);
      text(ctx, `N = ${p.N} 本　d = ${fmt(p.d)} μm　a = ${fmt(p.a)} μm　λ = ${fmt(p.lambda)} nm`, 10, 18, C.ink2);
      text(ctx, ms.th1 != null ? `d sinθ = mλ：1次 θ = ${fmt(ms.th1)}°　中央の明線の幅 ${fmt(ms.width)}°（数字は次数 m）` : '1次の回折光は出ない（d < λ）', 10, 34, C.ink3, { font: '11px -apple-system, sans-serif' });
    },
  },
  'optics.thinfilm': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model, t) {
      const W = V.W, H = V.H, col = waveColor(p.lambda), [n1, n, n3] = model.indices(p), [s1, s2] = model.shifts(p), ms = model.measures(p);
      const red = '#e0443a', small = { font: '11px -apple-system, sans-serif' };
      const geoTop = 58, geoBot = Math.round(H * 0.55), wavTop = geoBot + 10;
      const tint = (y0, y1, idx, x0 = 0, x1 = W) => { ctx.save(); ctx.fillStyle = C.accent; ctx.globalAlpha = 0.05 + 0.18 * (idx - 1); ctx.fillRect(x0, y0, x1 - x0, y1 - y0); ctx.restore(); };
      let yTop, yBot, xHit;   // 反射する2つの面（画面の y）と、光の当たる位置（画面の x）
      if (!p.setup) {
        const fh = Math.max(26, Math.min(60, (geoBot - geoTop) * 0.4)), ym = (geoTop + geoBot) / 2;
        yTop = ym - fh / 2; yBot = ym + fh / 2; xHit = W * 0.3;
        tint(yTop, yBot, n); tint(yBot, geoBot, n3);
        line(ctx, [[0, yTop], [W, yTop]], C.ink2, { width: 1.2 }); line(ctx, [[0, yBot], [W, yBot]], C.ink2, { width: 1.2 });
        text(ctx, `空気 n = 1.00`, W - 8, yTop - 6, C.ink3, { align: 'right', ...small });
        text(ctx, `膜 n = ${p.n.toFixed(2)}　厚さ ${fmt(p.d)} nm`, W - 8, (yTop + yBot) / 2 + 4, C.ink2, { align: 'right', ...small });
        text(ctx, `下の物質 n = ${p.ns.toFixed(2)}`, W - 8, geoBot - 4, C.ink3, { align: 'right', ...small });
      } else {
        // 上から見た縞（長さ 50 mm）とくさびの断面（角度は大きく描く）
        const x0 = 14, x1 = W - 14, sy = geoTop, sh = 16;
        for (let i = 0; i < x1 - x0; i++) { const D = model.Dmax(p) * i / (x1 - x0); ctx.fillStyle = col; ctx.globalAlpha = model.I(p, D); ctx.fillRect(x0 + i, sy, 1.2, sh); }
        ctx.globalAlpha = 1; ctx.strokeStyle = C.line; ctx.strokeRect(x0, sy, x1 - x0, sh);
        const g1 = sy + sh + 16, gap = Math.max(18, (geoBot - g1) * 0.38), plate = 12;
        xHit = x0 + (x1 - x0) * Math.min(1, model.xOf(p, p.d) / WEDGE);
        const yUp = (x) => g1 + plate + gap * (1 - (x - x0) / (x1 - x0));   // 上の板の下面
        yBot = g1 + plate + gap; yTop = yUp(xHit);
        line(ctx, [[x0, g1 + gap], [x1, g1], [x1, g1 + plate], [x0, g1 + plate + gap]], C.ink2, { width: 1.2, close: true, fill: C.line });
        ctx.fillStyle = C.line; ctx.fillRect(x0, yBot, x1 - x0, plate); ctx.strokeStyle = C.ink2; ctx.strokeRect(x0, yBot, x1 - x0, plate);
        ctx.fillStyle = C.ink2; ctx.fillRect(x1 - 4, g1 + plate, 4, gap);
        text(ctx, `h = ${fmt(p.h)} μm`, x1 - 8, g1 + plate + gap / 2 + 4, C.ink2, { align: 'right', ...small });
        text(ctx, '上から見た縞', x0, sy - 4, C.ink3, small);
        line(ctx, [[xHit, sy - 2], [xHit, sy + sh + 2]], C.ink, { width: 2 });
        text(ctx, `縞の間隔 ${fmt(ms.dx)} mm`, x1, sy - 4, C.ink3, { align: 'right', ...small });
      }
      // 光線：入射 → 上の面で反射（1）／下の面で反射（2）。ほぼ垂直だが、見やすく少し傾けて描く
      const sl = 0.35, up = Math.min(46, yTop - geoTop + 10);
      line(ctx, [[xHit - up * sl - 4, yTop - up], [xHit, yTop]], red, { width: 2 });
      arrow(ctx, xHit, yTop, xHit + up * sl, yTop - up, red, { width: 1.6, head: 7 });
      line(ctx, [[xHit, yTop], [xHit + (yBot - yTop) * sl, yBot]], red, { width: 1.2, dash: [3, 2] });
      line(ctx, [[xHit + (yBot - yTop) * sl, yBot], [xHit + 2 * (yBot - yTop) * sl, yTop]], red, { width: 1.2, dash: [3, 2] });
      arrow(ctx, xHit + 2 * (yBot - yTop) * sl, yTop, xHit + 2 * (yBot - yTop) * sl + up * sl, yTop - up, red, { width: 1.6, head: 7 });
      const l1 = `1：${s1 ? 'π ずれる' : 'ずれない'}`; ctx.font = small.font;
      text(ctx, l1, Math.max(4 + ctx.measureText(l1).width, xHit - up * sl - 6), yTop - up + 10, C.ink2, { align: 'right', ...small });
      text(ctx, `2：${s2 ? 'π ずれる' : 'ずれない'}`, xHit + 2 * (yBot - yTop) * sl + up * sl + 6, yTop - up + 10, C.ink2, small);
      // 下：反射光1・2 と重ね合わせ（位相差 δ）
      const rows = 3, rh = (H - wavTop - 6) / rows, wx0 = 92, wx1 = W - 12, delta = model.delta(p, p.d), kpx = 2 * Math.PI / 46, om = 2 * Math.PI * 0.8 * t;
      const bright = s.Inow > 0.75, dark = s.Inow < 0.25;
      for (let r = 0; r < rows; r++) {
        const yc = wavTop + rh * (r + 0.5), amp = rh * (r === 2 ? 0.42 : 0.24), pts = [];
        for (let x = wx0; x <= wx1; x += 2) {
          const a = Math.sin(kpx * (x - wx0) - om), b = Math.sin(kpx * (x - wx0) - om - delta);
          pts.push([x, yc - amp * (r === 0 ? a : r === 1 ? b : (a + b) / 2)]);
        }
        line(ctx, [[wx0, yc], [wx1, yc]], C.line, { width: 1 });
        line(ctx, pts, r === 2 ? C.accent : r === 0 ? C.comp : C.cur, { width: r === 2 ? 2.4 : 1.6 });
        text(ctx, ['反射光 1', '反射光 2', '重ね合わせ'][r], 10, yc + 4, r === 2 ? C.accent : C.ink2, small);
      }
      const m2 = 2 * p.n * p.d / p.lambda;
      text(ctx, `2nD = ${fmt(2 * p.n * p.d)} nm = ${fmt(m2)}λ、位相のずれの差 ${s1 !== s2 ? 'π' : '0'}`, 10, 18, C.ink2);
      text(ctx, bright ? '→ 強め合う（明るい）' : dark ? '→ 弱め合う（暗い）' : '→ 中くらい', 10, 34, bright ? C.good : dark ? C.force : C.ink2, { font: 'bold 12px -apple-system, sans-serif' });
    },
  },
};

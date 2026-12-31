// 原子の描画
import { arrow, line, text, fmt } from './draw.js';
import { waveColor } from './optics.js';
export const FILE_VERSION = '0.7.2';

export const ATOMIC = {
  'atom.photoelectric': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, lam = 3e8 / (p.f * 1e14) * 1e9;
      const col = lam >= 380 && lam <= 780 ? waveColor(lam) : (lam < 380 ? '#8a6bd8' : '#b0453a');
      const kx = W * 0.25, ax = W * 0.72, top = H * 0.25, bot = H * 0.75;
      ctx.fillStyle = C.ink2; ctx.fillRect(kx - 6, top, 12, bot - top); ctx.fillRect(ax - 4, top, 8, bot - top);
      text(ctx, '陰極（金属）', kx, bot + 18, C.ink2, { align: 'center', font: '11px sans-serif' }); text(ctx, '陽極', ax, bot + 18, C.ink2, { align: 'center', font: '11px sans-serif' });
      for (let i = 0; i < 1 + Math.round(5 * p.I); i++) { const y = top + 14 + i * 14; arrow(ctx, 14, y - 20, kx - 8, y, col, { width: 2 }); }
      text(ctx, `${lam >= 380 && lam <= 780 ? '可視光' : lam < 380 ? '紫外線' : '赤外線'} λ = ${fmt(lam)} nm`, 10, 16, C.ink2, { font: '11px sans-serif' });
      if (s.emit) {
        const n = Math.round(3 + 6 * p.I), reach = s.Icur / Math.max(p.I, 1e-9);
        for (let i = 0; i < n; i++) { const y = top + 10 + (bot - top - 20) * i / Math.max(1, n - 1), go = i / n < reach; arrow(ctx, kx + 8, y, go ? ax - 8 : kx + 8 + (ax - kx) * 0.45, y, go ? C.accent : C.ink3, { width: 1.4, head: 6 }); }
        text(ctx, `飛び出す電子の運動エネルギーの最大値 K₀ = ${fmt(s.K0)} eV`, 10, H - 10, C.accent, { font: '12px sans-serif' });
      } else text(ctx, '電子は飛び出さない（hf < W）', 10, H - 10, C.force, { font: 'bold 12px sans-serif' });
      text(ctx, `陽極の電位 V = ${fmt(p.V)} V`, ax - 20, top - 10, C.ink2, { align: 'center', font: '11px sans-serif' });
    },
  },
  'atom.decay': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model, t) {
      const W = V.W, H = V.H, ts = model.times(p), n = ts.length, cols = Math.ceil(Math.sqrt(n * (W - 20) / (H - 40))), rows = Math.ceil(n / cols);
      const cell = Math.min((W - 20) / cols, (H - 40) / rows), r = Math.max(1.2, cell * 0.35);
      ts.forEach((td, i) => {
        const x = 10 + (i % cols + 0.5) * cell, y = 30 + (Math.floor(i / cols) + 0.5) * cell;
        ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fillStyle = td > t ? C.force : C.line; ctx.fill();
      });
      text(ctx, `残っている原子核 ${s.N} 個（期待値 ${fmt(s.Nth)}）　経過 ${fmt(t / p.T)} 半減期`, 10, 18, C.ink2);
    },
  },
  // ---- v0.7.5（S2）
  'atom.hydrogen': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, narrow = W < 520, L = model.levels(p), t = model.transition(p);
      const x0 = 46, x1 = narrow ? W * 0.56 : W * 0.5, y0 = 30, y1 = narrow ? H * 0.6 : H - 26, Y = (E) => y0 + (y1 - y0) * (E / -p.E1);
      // 準位（エネルギーに比例した高さ。n が大きいほど上に詰まる）
      for (const l of L) {
        const on = l.n === t.ni || l.n === t.nf, y = Y(l.E);
        line(ctx, [[x0, y], [x1, y]], on ? C.ink : C.ink3, { width: on ? 2 : 1, dash: l.inf ? [5, 4] : null });
        const lab = l.inf ? 'n = ∞' : `n = ${l.n}`;
        if (l.n <= 3 || l.inf || on) text(ctx, lab, x0 - 4, y + (l.inf ? -2 : 4) + (on && l.n > 3 && !l.inf ? 10 : 0), on ? C.ink : C.ink3, { align: 'right', font: '10px sans-serif' });
        if (l.n <= 3 || l.inf) text(ctx, `${fmt(l.E)} eV`, x1 + 4, y + 4, C.ink3, { font: '10px sans-serif' });
      }
      // 遷移の矢印と光子
      const nmv = (lam) => (lam >= 380 && lam <= 780 ? waveColor(lam) : lam < 380 ? '#8a6bd8' : '#b0453a');
      const lamNm = t.lam * 1e9, col = t.kind === 'none' ? C.ink3 : nmv(lamNm), ax = (x0 + x1) / 2;
      if (t.kind !== 'none') {
        arrow(ctx, ax, Y(t.Ei), ax, Y(t.Ef), t.kind === 'emission' ? C.force : C.accent, { width: 2.6 });
        // 光子（波の線）：放出は外へ、吸収は外から
        // 光子の波の線（狭い画面では、準位の値の文字と重ならないよう左へ）
        const yy = (Y(t.Ei) + Y(t.Ef)) / 2, dir = narrow ? -1 : 1, xa = ax + 8 * dir, xb = narrow ? x0 + 8 : ax + Math.min(120, (x1 - ax) + 30);
        ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath();
        for (let k = 0; k <= 60; k++) { const x = xa + (xb - xa) * k / 60, y = yy + 5 * Math.sin(k / 60 * 6 * Math.PI); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
        ctx.stroke(); ctx.restore();
        if (t.kind === 'emission') arrow(ctx, xb - 2 * dir, yy, xb + 10 * dir, yy, col, { width: 2, head: 7 }); else arrow(ctx, xa + 10 * dir, yy, xa - 2 * dir, yy, col, { width: 2, head: 7 });
        text(ctx, 'hν', (xa + xb) / 2, yy - 10, col, { align: 'center', font: 'italic 12px serif' });
      }
      const series = t.kind === 'emission' ? { 1: 'ライマン系列', 2: 'バルマー系列', 3: 'パッシェン系列' }[t.nf] : null;
      const band = !Number.isFinite(lamNm) ? '' : lamNm < 380 ? '紫外線' : lamNm > 780 ? '赤外線' : '可視光';
      const head = t.kind === 'none' ? '遷移なし（同じ状態）' : t.type === 'ionization' ? 'イオン化（電子が離れる）' : t.kind === 'emission' ? '光子を放出' : '光子を吸収';
      const rows = [head, series ? `${series}（n → ${t.nf}）` : '', `光子のエネルギー ${fmt(t.Eph)} eV`, `振動数 ${fmt(t.nu / 1e14)}×10¹⁴ Hz`, Number.isFinite(lamNm) ? `波長 ${fmt(lamNm)} nm（${band}）` : ''].filter(Boolean);
      // 広い画面は右に、狭い画面は図の下に2列で
      const at = (i) => (narrow ? [i < 3 ? 10 : W / 2 + 6, y1 + 30 + (i % 3) * 17] : [W * 0.6, 40 + i * 18]);
      rows.forEach((r, i) => { const [x, y] = at(i); text(ctx, r, x, y, i === 0 ? C.ink : C.ink2, { font: i === 0 ? 'bold 12px sans-serif' : '11px sans-serif' }); });
      if (Number.isFinite(lamNm) && t.kind !== 'none') { const [x, y] = narrow ? [W / 2 + 6, y1 + 30 + (rows.length - 3) * 17] : [W * 0.6, 40 + rows.length * 18]; ctx.fillStyle = col; ctx.fillRect(x, y - 6, 50, 10); }
      text(ctx, 'E_n = −E₁/n²（水素原子）', 10, 16, C.ink2, { font: '11px sans-serif' });
    },
  },
  'atom.xray': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, narrow = W < 520;
      // X線管：陰極（フィラメント）から電子が加速されて陽極に当たり、X線が出る
      const tx0 = 14, tx1 = narrow ? W - 14 : W * 0.58, ty = narrow ? H * 0.26 : H * 0.42, th = narrow ? 66 : 96;
      ctx.strokeStyle = C.ink2; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.ellipse((tx0 + tx1) / 2, ty, (tx1 - tx0) / 2, th / 2, 0, 0, 2 * Math.PI); ctx.stroke();
      const kx = tx0 + (tx1 - tx0) * 0.14, axx = tx0 + (tx1 - tx0) * 0.78;
      ctx.save(); ctx.strokeStyle = C.cur; ctx.lineWidth = 1.6; ctx.beginPath(); for (let k = 0; k <= 8; k++) { const y = ty - 14 + 28 * k / 8; ctx.lineTo(kx + (k % 2 ? 5 : -5), y); } ctx.stroke(); ctx.restore();
      // 陽極（斜めの面）
      ctx.fillStyle = C.ink2; ctx.beginPath(); ctx.moveTo(axx, ty - 22); ctx.lineTo(axx + 18, ty - 22); ctx.lineTo(axx + 18, ty + 22); ctx.lineTo(axx - 12, ty + 22); ctx.closePath(); ctx.fill();
      text(ctx, '陰極', kx, ty + th / 2 - 6, C.ink3, { align: 'center', font: '10px sans-serif' }); text(ctx, `陽極（Z = ${p.Z}）`, axx + 4, ty - 28, C.ink2, { align: 'center', font: '10px sans-serif' });
      for (let k = -1; k <= 1; k++) arrow(ctx, kx + 10, ty + k * 8, axx - 8 + k * 4, ty + k * 8, C.accent, { width: 1.2, head: 6 });
      text(ctx, `電子 eV = ${fmt(p.V)} keV`, (kx + axx) / 2, ty - 14, C.accent, { align: 'center', font: '11px sans-serif' });
      // X線（下向き。最短波長ほど短い波の線）
      const xr = axx, yr = ty + 24, len = narrow ? H * 0.2 : H * 0.22, sp = narrow ? [-44, -26, -8] : [-26, 0, 26];
      ctx.save(); ctx.strokeStyle = C.comp; ctx.lineWidth = 1.6;
      for (const dx of sp) { ctx.beginPath(); for (let k = 0; k <= 40; k++) { const y = yr + len * k / 40, x = xr + dx * k / 40 + 3 * Math.sin(k * 1.4); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); }
      ctx.restore();
      text(ctx, 'X線', xr + sp[2] + 10, yr + len * 0.7, C.comp, { font: '11px sans-serif' });
      // 陽極の原子の殻（K・L・M）と、特性X線の遷移
      const cx = narrow ? W * 0.2 : W * 0.8, cy = narrow ? H * 0.62 : H * 0.42, R = narrow ? Math.min(W * 0.14, H * 0.15) : Math.min(W * 0.14, H * 0.32);
      ctx.beginPath(); ctx.arc(cx, cy, 5, 0, 2 * Math.PI); ctx.fillStyle = C.ink; ctx.fill();
      ['K', 'L', 'M'].forEach((n, i) => { const r = R * (i + 1) / 3; ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI); ctx.strokeStyle = C.line; ctx.lineWidth = 1.2; ctx.stroke(); text(ctx, n, cx + r * 0.71 + 2, cy - r * 0.71 - 2, C.ink3, { font: '10px sans-serif' }); });
      const on = !!s.on;
      // K殻の空き（はじき出された電子）と、L→K（Kα）・M→K（Kβ）
      ctx.beginPath(); ctx.arc(cx - R / 3, cy, 4, 0, 2 * Math.PI); ctx.strokeStyle = on ? C.force : C.ink3; ctx.lineWidth = 1.4; ctx.stroke(); if (!on) { ctx.fillStyle = C.ink3; ctx.fill(); }
      if (on) {
        arrow(ctx, cx - R / 3 - 6, cy - 6, cx - R * 0.8, cy - R * 0.5, C.force, { width: 1.2, head: 6 });
        arrow(ctx, cx - R * 2 / 3 * 0.71, cy + R * 2 / 3 * 0.71, cx - R / 3 - 3, cy + 5, C.cur, { width: 1.6, head: 6 });
        arrow(ctx, cx - R * 0.26, cy + R * 0.97, cx - R / 3 + 1, cy + 6, C.comp, { width: 1.2, head: 6 });
        text(ctx, 'Kα', cx - R * 2 / 3 * 0.71 - 4, cy + R * 2 / 3 * 0.71 + 4, C.cur, { align: 'right', font: '10px sans-serif' });
        text(ctx, 'Kβ', cx - R * 0.26 + 4, cy + R * 0.97 + 10, C.comp, { font: '10px sans-serif' });
      }
      const rows = [
        [`λ_min = hc/(eV) = ${fmt(s.lmin)} nm`, C.ink],
        [on ? `Kα ${fmt(s.lKa)} nm・Kβ ${fmt(s.lKb)} nm（モデルの値）` : `特性X線なし（${fmt(s.EK)} kV 以上で出る）`, on ? C.cur : C.force],
      ];
      rows.forEach(([r, col], i) => text(ctx, r, 14, H - 30 + i * 18, col, { font: narrow ? '11px sans-serif' : '12px sans-serif' }));
      text(ctx, '連続X線の最短波長は電圧で、特性X線の波長は陽極の物質で決まる', 10, 16, C.ink2, { font: '11px sans-serif' });
    },
  },
};

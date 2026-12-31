// 熱の描画
import { arrow, line, text, fmt } from './draw.js';
import { V0 } from '../models/thermo/pv.js';
export const FILE_VERSION = '0.7.2';

export const THERMO = {
  'thermo.molecules': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model, t) {
      const W = V.W, H = V.H, size = Math.min(W * 0.6, H - 40), x0 = 14, y0 = (H - size) / 2;
      ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.strokeRect(x0, y0, size, size);
      ctx.fillStyle = C.force; ctx.globalAlpha = 0.18; ctx.fillRect(x0 + size - 4, y0, 4, size); ctx.globalAlpha = 1;
      const vr = model.measures(p).vrms;
      for (const m of model.positions(p, t)) {
        const depth = 0.55 + 0.45 * m.z;
        ctx.beginPath(); ctx.arc(x0 + m.x * size, y0 + (1 - m.y) * size, 2.4 * depth + 0.6, 0, 2 * Math.PI);
        const u = Math.min(1, m.v / (2 * vr)); ctx.fillStyle = `rgb(${Math.round(60 + 190 * u)},${Math.round(110 - 40 * u)},${Math.round(220 - 170 * u)})`; ctx.fill();
      }
      const tx = x0 + size + 16;
      text(ctx, '右の壁にぶつかった', tx, y0 + 16, C.ink2, { font: '11px sans-serif' });
      text(ctx, '力積から測った圧力', tx, y0 + 30, C.ink2, { font: '11px sans-serif' });
      text(ctx, `${fmt(s.P)} Pa`, tx, y0 + 50, C.force, { font: 'bold 14px sans-serif' });
      text(ctx, '理論 N m⟨v²⟩/(3V)', tx, y0 + 76, C.ink2, { font: '11px sans-serif' });
      text(ctx, `${fmt(s.Pth)} Pa`, tx, y0 + 96, C.ink, { font: 'bold 14px sans-serif' });
      text(ctx, `√⟨v²⟩ = ${fmt(vr)} m/s`, tx, y0 + 122, C.ink2, { font: '11px sans-serif' });
    },
  },
  'thermo.pv': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C) {
      const W = V.W, H = V.H, cyl = { x: 30, y: 40, w: Math.min(W * 0.62, 300), h: H - 110 };
      const maxV = V0 * Math.max(3, p.ratio), len = cyl.w * s.V / maxV;
      ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(cyl.x + cyl.w + 20, cyl.y); ctx.lineTo(cyl.x, cyl.y); ctx.lineTo(cyl.x, cyl.y + cyl.h); ctx.lineTo(cyl.x + cyl.w + 20, cyl.y + cyl.h); ctx.stroke();
      const temp = Math.max(0, Math.min(1, (s.T - 100) / 800));
      ctx.fillStyle = `rgb(${Math.round(80 + 170 * temp)},${Math.round(130 - 60 * temp)},${Math.round(230 - 180 * temp)})`; ctx.globalAlpha = 0.35; ctx.fillRect(cyl.x + 2, cyl.y + 2, len, cyl.h - 4); ctx.globalAlpha = 1;
      ctx.fillStyle = C.ink2; ctx.fillRect(cyl.x + len, cyl.y + 3, 10, cyl.h - 6); line(ctx, [[cyl.x + len + 10, cyl.y + cyl.h / 2], [cyl.x + cyl.w + 40, cyl.y + cyl.h / 2]], C.ink2, { width: 4 });
      const proc = ['等温変化', '定圧変化', '定積変化', '断熱変化'][Math.round(p.proc)];
      text(ctx, proc, 10, 18, C.ink, { font: 'bold 13px sans-serif' });
      text(ctx, `T = ${fmt(s.T)} K`, cyl.x + cyl.w + 34, cyl.y + 16, C.ink, { font: '12px sans-serif' });
      text(ctx, `Q = ΔU + W：${fmt(s.Q)} = ${fmt(s.dU)} + ${fmt(s.W)} [J]`, 10, V.H - 8, C.ink2, { font: '11px sans-serif' });
      if (Math.abs(s.Q) > 1) {
        const inn = s.Q > 0, ax = cyl.x + 40, ay = cyl.y + cyl.h + 34;
        arrow(ctx, ax, inn ? ay : ay - 26, ax, inn ? ay - 26 : ay, inn ? C.force : C.vel, { label: inn ? '熱を吸収' : '熱を放出', font: '11px sans-serif' });
      }
    },
  },
  // ---- v0.7.5（S2）
  'thermo.maxwell': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      // 200 個の分子を、速さの分布に従って速さの軸に積み上げる（ドットの柱の高さが、その速さの分子の数）
      const W = V.W, H = V.H, v = tr.obs.v, P = tr.obs.P, vmax = v[v.length - 1], N = 200, nb = Math.max(18, Math.min(40, Math.round(W / 14)));
      const x0 = 16, x1 = W - 16, yb = H - 46, X = (u) => x0 + (x1 - x0) * u / vmax;
      const cum = (u) => model.cumulative(p, u), counts = [];
      let acc = 0; for (let k = 0; k < nb; k++) { const a = Math.round(N * cum(vmax * (k + 1) / nb)); counts.push(a - acc); acc = a; }
      const r = Math.min((x1 - x0) / nb / 2.4, (yb - 60) / (Math.max(...counts) * 2.2)), ve = s.ve;
      counts.forEach((c, k) => {
        const u = vmax * (k + 0.5) / nb, fast = ve > 0 && u > ve, t = Math.min(1, u / (2 * s.vrms));
        for (let j = 0; j < c; j++) { ctx.beginPath(); ctx.arc(X(u), yb - r - j * 2.2 * r, r, 0, 2 * Math.PI); ctx.fillStyle = fast ? C.force : `rgb(${Math.round(60 + 190 * t)},${Math.round(110 - 40 * t)},${Math.round(220 - 170 * t)})`; ctx.fill(); }
      });
      line(ctx, [[x0, yb], [x1, yb]], C.ink2, { width: 1.2 });
      text(ctx, '速さ v [m/s]', x1, yb + 30, C.ink3, { align: 'right', font: '10px sans-serif' });
      for (const u of [0, 0.25, 0.5, 0.75, 1].map(f => f * vmax)) text(ctx, fmt(Math.round(u)), X(u), yb + 13, C.ink3, { align: 'center', font: '10px sans-serif' });
      const marks = [['v_p', s.vp, C.accent], ['v̄', s.vmean, C.comp], ['√⟨v²⟩', s.vrms, C.cur]];
      marks.forEach(([lab, u, col], i) => { line(ctx, [[X(u), 52 + i * 14], [X(u), yb]], col, { width: 1.4, dash: [4, 3] }); text(ctx, `${lab} ${fmt(u)}`, X(u) + 3, 60 + i * 14, col, { font: '11px sans-serif' }); });
      if (ve > 0 && ve <= vmax) { line(ctx, [[X(ve), 40], [X(ve), yb]], C.force, { width: 1.8 }); text(ctx, `脱出速度 ${fmt(ve)}`, X(ve) - 3, 44, C.force, { align: 'right', font: '11px sans-serif' }); }
      text(ctx, `分子 ${N} 個の速さ（T = ${fmt(p.T)} K、M = ${fmt(p.M)} g/mol）`, 10, 16, C.ink2, { font: '11px sans-serif' });
      text(ctx, ve > 0 ? `脱出速度より速い割合 ${fmt(s.frac)}` : '', 10, 32, C.force, { font: '11px sans-serif' });
    },
  },
  'thermo.cycle': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, c = model.cycle(p), narrow = W < 520;
      const gx0 = 44, gx1 = narrow ? W - 12 : W * 0.62, gy0 = 26, gy1 = narrow ? H - 66 : H - 30;
      const Vs = tr.obs.V, Ps = tr.obs.P, vmin = 0, vmax = Math.max(...Vs) * 1.12, pmax = Math.max(...Ps) * 1.12;
      const X = (v) => gx0 + (gx1 - gx0) * (v - vmin) / (vmax - vmin), Y = (pp) => gy1 - (gy1 - gy0) * pp / pmax;
      line(ctx, [[gx0, gy0], [gx0, gy1], [gx1, gy1]], C.ink2, { width: 1.2 });
      text(ctx, 'P', gx0 - 6, gy0 + 4, C.ink2, { align: 'right', font: 'italic 13px serif' }); text(ctx, 'V', gx1, gy1 + 14, C.ink2, { align: 'right', font: 'italic 13px serif' });
      // 囲む面積（正味の仕事）
      ctx.save(); ctx.beginPath(); Vs.forEach((v, i) => (i ? ctx.lineTo(X(v), Y(Ps[i])) : ctx.moveTo(X(v), Y(Ps[i])))); ctx.closePath(); ctx.fillStyle = C.accent; ctx.globalAlpha = 0.1; ctx.fill(); ctx.restore();
      // 過程ごと：吸熱（赤）・放熱（青）・断熱（灰）
      const NAME = { isochoric: '定積', isobaric: '定圧', isothermal: '等温', adiabatic: '断熱' };
      for (const pr of c.processes) {
        const col = Math.abs(pr.Q) < 1e-9 * Math.abs(c.Qin || 1) ? C.ink2 : pr.Q > 0 ? C.force : C.vel;
        const pts = pr.path.map(([v, pp]) => [X(v * 1e3), Y(pp / 1e5)]);
        line(ctx, pts, col, { width: 2.4 });
        // 途中の向きの矢じり（長さを一定に）
        const m = Math.floor(pts.length / 2), a = pts[Math.max(0, m - 3)], b = pts[Math.min(pts.length - 1, m + 3)], dx = b[0] - a[0], dy = b[1] - a[1], dl = Math.hypot(dx, dy) || 1;
        arrow(ctx, pts[m][0] - dx / dl * 7, pts[m][1] - dy / dl * 7, pts[m][0] + dx / dl * 7, pts[m][1] + dy / dl * 7, col, { width: 2.4, head: 11 });
        if (!narrow) text(ctx, NAME[pr.kind], (a[0] + b[0]) / 2 + 8, (a[1] + b[1]) / 2 - 6, col, { font: '10px sans-serif' });
      }
      for (const st of c.states) { const x = X(st.V * 1e3), y = Y(st.P / 1e5); ctx.beginPath(); ctx.arc(x, y, 3.5, 0, 2 * Math.PI); ctx.fillStyle = C.ink; ctx.fill(); text(ctx, st.name, x + 6, y - 6, C.ink, { font: 'bold 12px sans-serif' }); }
      const shape = ['長方形（定積・定圧）', 'カルノー（等温・断熱）', 'オットー（断熱・定積）'][Math.round(p.shape)];
      const rows = [`正味の仕事 W = ${fmt(c.W)} J`, `吸収した熱 Q_入 = ${fmt(c.Qin)} J`, `熱効率 e = ${fmt(c.e)}`, `カルノー効率 ${fmt(c.eCarnot)}`];
      if (narrow) { text(ctx, shape, W - 10, 16, C.ink, { align: 'right', font: 'bold 11px sans-serif' }); rows.forEach((t, i) => text(ctx, t, i % 2 ? W / 2 + 4 : 10, H - 30 + Math.floor(i / 2) * 16, C.ink2, { font: '11px sans-serif' })); }
      else { const tx = W * 0.66; text(ctx, shape, tx, 40, C.ink, { font: 'bold 12px sans-serif' }); rows.forEach((t, i) => text(ctx, t, tx, 66 + i * 20, C.ink2, { font: '12px sans-serif' })); }
      const lx = narrow ? 10 : W * 0.66, ly = narrow ? H - 46 : 66 + 4 * 20 + 14;
      text(ctx, '赤：熱を吸収　青：熱を放出　灰：断熱', lx, ly, C.ink3, { font: '10px sans-serif' });
    },
  },
  'thermo.adiabatic': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, narrow = W < 520, cw = narrow ? W * 0.2 : Math.min(W * 0.14, 110), gap = narrow ? W * 0.05 : W * 0.05;
      const top = 44, bot = H - 72, Vmax = Math.max(...tr.obs.V), hOf = (v) => (bot - top - 14) * v / Vmax;
      const tcol = (T) => { const u = Math.max(0, Math.min(1, (T - 0.5 * p.T0) / (1.5 * p.T0))); return `rgb(${Math.round(70 + 180 * u)},${Math.round(130 - 60 * u)},${Math.round(230 - 180 * u)})`; };
      const cyl = (x, T, label, insulated) => {
        const h = hOf(s.V), yp = bot - h;
        ctx.fillStyle = tcol(T); ctx.globalAlpha = 0.4; ctx.fillRect(x, yp, cw, h); ctx.globalAlpha = 1;
        ctx.strokeStyle = C.ink; ctx.lineWidth = insulated ? 5 : 2; ctx.beginPath(); ctx.moveTo(x, top); ctx.lineTo(x, bot); ctx.lineTo(x + cw, bot); ctx.lineTo(x + cw, top); ctx.stroke();
        if (insulated) { ctx.strokeStyle = C.card; ctx.lineWidth = 1; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.moveTo(x, top); ctx.lineTo(x, bot); ctx.lineTo(x + cw, bot); ctx.lineTo(x + cw, top); ctx.stroke(); ctx.setLineDash([]); }
        ctx.fillStyle = C.ink2; ctx.fillRect(x + 2, yp - 8, cw - 4, 8); line(ctx, [[x + cw / 2, yp - 8], [x + cw / 2, top - 4]], C.ink2, { width: 3 });
        text(ctx, label, x + cw / 2, 14, C.ink, { align: 'center', font: 'bold 12px sans-serif' });
        text(ctx, `${fmt(T)} K`, x + cw / 2, bot + 16, C.ink, { align: 'center', font: '11px sans-serif' });
      };
      const xa = 12, xi = xa + cw + gap;
      cyl(xa, s.Ta, '断熱', true); cyl(xi, s.Ti, '等温', false);
      // 等温：熱源から熱を受けとる（膨張）・熱源へ出す（圧縮）
      ctx.fillStyle = C.force; ctx.globalAlpha = 0.15; ctx.fillRect(xi - 6, bot + 22, cw + 12, 12); ctx.globalAlpha = 1;
      text(ctx, `熱源 ${fmt(p.T0)} K`, xi + cw / 2, bot + 44, C.force, { align: 'center', font: '10px sans-serif' });
      if (Math.abs(s.Qi) > 1e-6 * p.n * p.R * p.T0) { const inn = s.Qi > 0; arrow(ctx, xi + cw / 2, inn ? bot + 22 : bot - 8, xi + cw / 2, inn ? bot - 8 : bot + 22, inn ? C.force : C.vel, { width: 2, head: 7 }); }
      text(ctx, `Q = ${fmt(s.Qi)} J`, xi + cw / 2, top - 12, C.ink2, { align: 'center', font: '10px sans-serif' });
      text(ctx, 'Q = 0', xa + cw / 2, top - 12, C.ink2, { align: 'center', font: '10px sans-serif' });
      // 小さな p–V 図：γ のちがう断熱線（点線）と、いまの断熱線（実線）・等温線
      const gx0 = xi + cw + (narrow ? 26 : 50), gx1 = W - 10, gy0 = 30, gy1 = H - 80;
      if (gx1 - gx0 > 80) {
        const V0 = p.V0, Vl = Math.min(V0, V0 * p.r), Vh = Math.max(V0, V0 * p.r), va = Vl * 0.85, vb = Vh * 1.1;
        const pmax = Math.max(model.adiabat(p, 3.5, va), p.n * p.R * p.T0 / (va * 1e-3) / 1e5) * 1.05;
        const X = (v) => gx0 + (gx1 - gx0) * (v - va) / (vb - va), Y = (pp) => gy1 - (gy1 - gy0) * pp / pmax;
        line(ctx, [[gx0, gy0], [gx0, gy1], [gx1, gy1]], C.ink2, { width: 1 });
        text(ctx, 'p', gx0 - 4, gy0 + 4, C.ink2, { align: 'right', font: 'italic 12px serif' }); text(ctx, 'V', gx1, gy1 + 13, C.ink2, { align: 'right', font: 'italic 12px serif' });
        const curve = (f, col, w, dash) => { const pts = []; for (let k = 0; k <= 60; k++) { const v = va + (vb - va) * k / 60, y = f(v); if (y <= pmax) pts.push([X(v), Y(y)]); } line(ctx, pts, col, { width: w, dash }); };
        curve((v) => p.n * p.R * p.T0 / (v * 1e-3) / 1e5, C.ink3, 1.4, null);
        for (const cv of model.NREF) if (Math.abs(cv - p.cv) > 1e-9) curve((v) => model.adiabat(p, cv, v), C.comp, 1, [3, 3]);
        curve((v) => model.adiabat(p, p.cv, v), C.accent, 2.2, null);
        ctx.beginPath(); ctx.arc(X(s.V), Y(s.Pa), 4, 0, 2 * Math.PI); ctx.fillStyle = C.accent; ctx.fill();
        ctx.beginPath(); ctx.arc(X(s.V), Y(s.Pi), 4, 0, 2 * Math.PI); ctx.fillStyle = C.ink2; ctx.fill();
        text(ctx, `γ = ${fmt(model.gamma(p.cv))}`, gx1, gy0 + 4, C.accent, { align: 'right', font: '11px sans-serif' });
        text(ctx, narrow ? '実線：断熱　灰：等温' : '実線：断熱（いまの γ）　灰：等温', gx0 + 4, gy1 + 26, C.ink3, { font: '10px sans-serif' });
        text(ctx, narrow ? '点線：ほかの γ' : '点線：ほかの γ（5/3・7/5・4/3）', gx0 + 4, gy1 + 38, C.ink3, { font: '10px sans-serif' });
      }
      text(ctx, `W：断熱 ${fmt(s.Wa)} J・等温 ${fmt(s.Wi)} J　ΔU（断熱）= ${fmt(s.dUa)} J`, 10, H - 6, C.ink2, { font: '11px sans-serif' });
    },
  },
};

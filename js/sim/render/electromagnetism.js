// 電磁気の描画
import { arrow, line, text, fmt } from './draw.js';
export const FILE_VERSION = '0.7.2';

function resistor(ctx, x, y, w, C, label) { ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.strokeRect(x - w / 2, y - 7, w, 14); if (label) text(ctx, label, x, y - 13, C.ink2, { align: 'center', font: '11px sans-serif' }); }

export const ELM = {
  'elm.charges': {
    bounds(p) { const L = 1.5 * p.d; return { xmin: -L, xmax: L, ymin: -0.75 * L, ymax: 0.75 * L }; },
    draw(ctx, V, s, p, tr, C, model) {
      const b = V.b;
      // 電位を色で（正：赤、負：青）
      const nx = 90, ny = Math.round(nx * (b.ymax - b.ymin) / (b.xmax - b.xmin)), img = ctx.createImageData(nx, ny);
      const scale = 9e9 * 1e-9 * Math.max(Math.abs(p.q1), Math.abs(p.q2), 0.1) / (0.5 * p.d);
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        const x = b.xmin + (b.xmax - b.xmin) * (i + 0.5) / nx, y = b.ymax - (b.ymax - b.ymin) * (j + 0.5) / ny;
        const v = Math.tanh(model.V(p, x, y) / scale), k = 4 * (j * nx + i);
        img.data[k] = v > 0 ? 255 : Math.round(255 * (1 + v)); img.data[k + 1] = Math.round(255 * (1 - Math.abs(v))); img.data[k + 2] = v < 0 ? 255 : Math.round(255 * (1 - v)); img.data[k + 3] = 70;
      }
      const tmp = document.createElement('canvas'); tmp.width = nx; tmp.height = ny; tmp.getContext('2d').putImageData(img, 0, 0);
      ctx.drawImage(tmp, V.X(b.xmin), V.Y(b.ymax), (b.xmax - b.xmin) * V.s, (b.ymax - b.ymin) * V.s);
      // 電気力線：正の電荷からは電場の向きに、負の電荷からは逆向きにたどる。
      //   負の電荷から出した線が正の電荷に着いたら、その線は正の電荷側で描いてあるので省く。
      //   電場が打ち消し合う点（中点など）に着いたら止め、そこから軸に垂直な2方向へ改めてたどる。
      const cs = model.charges(p), qmax = Math.max(...cs.map(c => Math.abs(c.q))) || 1;
      const Eref = 9e9 * qmax / (p.d * p.d), h = 0.012 * p.d;
      const trace = (x, y, dir) => {
        const pts = [[x, y]]; let end = 'out';
        for (let it = 0; it < 800; it++) {
          const [ex, ey] = model.E(p, x, y), e = Math.hypot(ex, ey);
          if (e < 2e-3 * Eref) { end = 'null'; break; }
          x += dir * h * ex / e; y += dir * h * ey / e; pts.push([x, y]);
          if (x < b.xmin || x > b.xmax || y < b.ymin || y > b.ymax) break;
          const hit = cs.find(q => Math.hypot(x - q.x, y - q.y) < 0.025 * p.d);
          if (hit) { end = hit.q > 0 ? 'pos' : 'neg'; break; }
        }
        return { pts, end };
      };
      const lines = [];
      for (const c of cs) {
        if (c.q === 0) continue;
        const dir = c.q > 0 ? 1 : -1, n = Math.max(4, Math.round(16 * Math.abs(c.q) / qmax));
        for (let k = 0; k < n; k++) {
          const a = 2 * Math.PI * k / n;
          const t = trace(c.x + 0.03 * p.d * Math.cos(a), c.y + 0.03 * p.d * Math.sin(a), dir);
          if (dir < 0 && t.end === 'pos') continue;
          lines.push(t.pts);
        }
      }
      // 電場が 0 になる点（x 軸上）から上下へ
      for (let i = 0, n = 600, prev = null; i <= n; i++) {
        const x = b.xmin + (b.xmax - b.xmin) * i / n, ex = model.E(p, x, 0)[0];
        if (prev && Math.sign(prev.ex) !== Math.sign(ex) && !cs.some(c => c.x > prev.x - 1e-12 && c.x <= x)) {
          let lo = prev.x, hi = x, flo = prev.ex;
          for (let it = 0; it < 40; it++) { const m = (lo + hi) / 2, fm = model.E(p, m, 0)[0]; if (Math.sign(fm) === Math.sign(flo)) { lo = m; flo = fm; } else hi = m; }
          const x0 = (lo + hi) / 2;
          for (const sy of [1, -1]) {
            const yy = sy * 0.02 * p.d, ey = model.E(p, x0, yy)[1];
            lines.push(trace(x0, yy, Math.sign(ey) * sy > 0 ? 1 : -1).pts);
          }
        }
        prev = { x, ex };
      }
      ctx.save(); ctx.strokeStyle = C.ink2; ctx.lineWidth = 1;
      for (const pts of lines) {
        ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(V.X(x), V.Y(y)) : ctx.moveTo(V.X(x), V.Y(y))); ctx.stroke();
      }
      ctx.restore();
      for (const c of cs) {
        ctx.beginPath(); ctx.arc(V.X(c.x), V.Y(c.y), 10, 0, 2 * Math.PI); ctx.fillStyle = c.q > 0 ? '#d7463b' : c.q < 0 ? '#3b6fd7' : C.ink3; ctx.fill();
        text(ctx, c.q > 0 ? '+' : c.q < 0 ? '−' : '0', V.X(c.x), V.Y(c.y) + 1, '#fff', { align: 'center', base: 'middle', font: 'bold 14px sans-serif' });
      }
      text(ctx, '線：電気力線（＋から−へ）　色：電位（赤が高く青が低い）', 10, 18, C.ink2, { font: '11px sans-serif' });
    },
  },
  'elm.rc': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C) {
      const W = V.W, H = V.H, l = W * 0.18, r = W * 0.82, tY = H * 0.28, bY = H * 0.78;
      line(ctx, [[l, bY], [l, tY], [r, tY], [r, bY], [l, bY]], C.ink, { width: 1.6 });
      ctx.fillStyle = C.card;
      if (p.mode >= 0.5) { ctx.fillRect(l - 14, (tY + bY) / 2 - 12, 28, 24); 
        // 縦の導線に入れる電池：極板は導線に垂直。電流は上の辺を右へ流れるので、上が正極（長い線）
        const by = (tY + bY) / 2;
        line(ctx, [[l, by - 13], [l, by - 5]], C.ink, { width: 1.6 }); line(ctx, [[l, by + 5], [l, by + 13]], C.ink, { width: 1.6 });
        line(ctx, [[l - 14, by - 5], [l + 14, by - 5]], C.ink, { width: 1.8 }); line(ctx, [[l - 7, by + 5], [l + 7, by + 5]], C.ink, { width: 4 });
        text(ctx, `E = ${fmt(p.E)} V`, l + 20, by + 4, C.ink2, { font: '11px sans-serif' });
      }
      else text(ctx, '（電池を外して放電）', l + 6, bY - 10, C.ink3, { font: '11px sans-serif' });
      ctx.fillRect(W / 2 - 30, tY - 8, 60, 16); resistor(ctx, W / 2, tY, 56, C, `R = ${fmt(p.R)} kΩ`);
      // コンデンサー：極板の電荷の量を記号の数で
      const cx = r, cy = (tY + bY) / 2; ctx.fillRect(cx - 18, cy - 8, 36, 16);
      line(ctx, [[cx - 18, cy - 6], [cx + 18, cy - 6]], C.ink, { width: 2.5 }); line(ctx, [[cx - 18, cy + 6], [cx + 18, cy + 6]], C.ink, { width: 2.5 });
      const frac = s.q / Math.max(p.C * p.E, 1e-12), n = Math.round(6 * frac);
      for (let i = 0; i < n; i++) { text(ctx, '+', cx - 15 + i * 6, cy - 12, '#d7463b', { font: 'bold 11px sans-serif' }); text(ctx, '−', cx - 15 + i * 6, cy + 18, '#3b6fd7', { font: 'bold 11px sans-serif' }); }
      text(ctx, `C = ${fmt(p.C)} μF`, cx - 24, cy + 4, C.ink2, { font: '11px sans-serif', align: 'right' });   // 右に書くと狭い画面で切れる
      const Imax = p.E / p.R, k = Math.abs(s.I) / Math.max(Imax, 1e-12);
      if (k > 0.01) arrow(ctx, W / 2 - 30 * Math.sign(s.I), tY - 22, W / 2 - 30 * Math.sign(s.I) + Math.sign(s.I) * (20 + 50 * k), tY - 22, C.cur, { width: 1.5 + 2.5 * k, label: 'I', font: 'italic 13px serif' });
      text(ctx, p.mode >= 0.5 ? '充電' : '放電', 10, 18, C.ink2, { font: 'bold 12px sans-serif' });
      text(ctx, `τ = RC = ${fmt(p.R * p.C * 1e-3)} s`, 10, 34, C.ink2);
    },
  },
  'elm.lorentz': {
    bounds(p, tr) { const r = Math.max(...tr.obs.y.map(Math.abs)) / 2 || 1; return { xmin: -1.4 * r, xmax: 1.4 * r, ymin: -2.3 * r, ymax: 0.5 * r }; },
    draw(ctx, V, s, p, tr, C) {
      const b = V.b, step = (b.xmax - b.xmin) / 9;
      for (let x = b.xmin + step / 2; x < b.xmax; x += step) for (let y = b.ymin + step / 2; y < b.ymax; y += step) { ctx.beginPath(); ctx.arc(V.X(x), V.Y(y), 2.2, 0, 2 * Math.PI); ctx.fillStyle = C.ink3; ctx.fill(); }
      text(ctx, '・：磁場（裏から表の向き）', 10, 18, C.ink2, { font: '11px sans-serif' });
      line(ctx, tr.states.map(q => [V.X(q.x), V.Y(q.y)]), C.ink3, { width: 1, dash: [4, 4] });
      const X = V.X(s.x), Y = V.Y(s.y), v = Math.hypot(s.vx, s.vy), L = 0.35 * (b.xmax - b.xmin) * V.s / 2;
      arrow(ctx, X, Y, X + s.vx / v * L, Y - s.vy / v * L, C.vel, { label: 'v' });
      // 力は円の中心（0, −r）の向き
      const cy = -Math.max(...tr.obs.y.map(Math.abs)) / 2, dx = 0 - s.x, dy = cy - s.y, d = Math.hypot(dx, dy) || 1;
      arrow(ctx, X, Y, X + dx / d * L * 0.8, Y - dy / d * L * 0.8, C.force, { label: 'qvB' });
      ctx.beginPath(); ctx.arc(X, Y, 7, 0, 2 * Math.PI); ctx.fillStyle = '#d7463b'; ctx.fill();
      text(ctx, '+', X, Y + 1, '#fff', { align: 'center', base: 'middle', font: 'bold 11px sans-serif' });
    },
  },
  'elm.induction': {
    // 棒が遠くまで進むので、画面は棒を追いかける（はじめの 2.5 m より先は、棒が画面の中ほどに来るようにずらす）
    bounds(p) { return { xmin: -0.7, xmax: 3.6, ymin: -0.35 * p.l - 0.3, ymax: 1.35 * p.l + 0.3 }; },
    draw(ctx, V, s, p, tr, C) {
      const b = V.b, off = Math.max(0, s.x - 2.2), X = (x) => V.X(x - off);
      const grid = 0.4;
      for (let x = Math.floor((b.xmin + off) / grid) * grid + grid / 2; x < b.xmax + off; x += grid) for (let y = 0.1; y < p.l; y += 0.25) { ctx.beginPath(); ctx.arc(X(x), V.Y(y), 1.8, 0, 2 * Math.PI); ctx.fillStyle = C.ink3; ctx.fill(); }
      line(ctx, [[X(-0.4), V.Y(0)], [V.X(b.xmax), V.Y(0)]], C.ink, { width: 2 }); line(ctx, [[X(-0.4), V.Y(p.l)], [V.X(b.xmax), V.Y(p.l)]], C.ink, { width: 2 });
      line(ctx, [[X(-0.4), V.Y(0)], [X(-0.4), V.Y(p.l)]], C.ink, { width: 1.6 });
      ctx.fillStyle = C.card; ctx.fillRect(X(-0.4) - 8, V.Y(p.l / 2) - 20, 16, 40); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.strokeRect(X(-0.4) - 7, V.Y(p.l / 2) - 18, 14, 36);
      text(ctx, 'R', X(-0.4) - 16, V.Y(p.l / 2) + 4, C.ink2, { align: 'right' });
      // 距離の目盛り（1 m ごと）：画面がずれても進んだ距離がわかるように
      for (let m = Math.ceil(off); m <= off + b.xmax; m++) text(ctx, `${m} m`, X(m), V.Y(-0.12) + 14, C.ink3, { align: 'center', font: '10px sans-serif' });
      line(ctx, [[X(s.x), V.Y(-0.12)], [X(s.x), V.Y(p.l + 0.12)]], C.accent, { width: 6 });
      const big = Math.max(p.F, s.Fm, 1e-9);
      if (p.F > 0) arrow(ctx, X(s.x), V.Y(p.l / 2), X(s.x) + p.F / big * 60, V.Y(p.l / 2), C.ink, { label: 'F' });
      if (s.Fm > 1e-9) arrow(ctx, X(s.x), V.Y(p.l / 2) + 18, X(s.x) - s.Fm / big * 60, V.Y(p.l / 2) + 18, C.force, { label: 'IlB' });
      if (s.v > 1e-6) arrow(ctx, X(s.x), V.Y(p.l + 0.22), X(s.x) + Math.min(80, 12 + s.v * 12), V.Y(p.l + 0.22), C.vel, { label: 'v' });
      // 回路を流れる電流の向き（棒の中は、右手の法則で決まる向き）
      if (s.I > 1e-6) arrow(ctx, X(s.x) + 10, V.Y(p.l * 0.8), X(s.x) + 10, V.Y(p.l * 0.2), C.cur, { width: 1.6, label: 'I', font: 'italic 12px serif' });
      text(ctx, '・：磁場（裏から表の向き）', 10, 18, C.ink2, { font: '11px sans-serif' });
      text(ctx, `起電力 vBl = ${fmt(s.emf)} V　電流 ${fmt(s.I)} A`, 10, 34, C.ink2);
    },
  },
  'elm.rlc': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      // 回転するベクトル（フェーザー）：電流の向きを基準に vR・vL・vC と電源電圧 v
      const W = V.W, H = V.H, cx = W * 0.3, cy = H / 2 + 10, { XL, XC, I0 } = model.parts(p);
      const vmax = Math.max(p.V0, XL * I0, XC * I0, p.R * I0, 1e-9), k = (Math.min(W, H) * 0.33) / vmax, th = s.ph;
      ctx.beginPath(); ctx.arc(cx, cy, p.V0 * k, 0, 2 * Math.PI); ctx.strokeStyle = C.line; ctx.stroke();
      line(ctx, [[cx - H * 0.45, cy], [cx + H * 0.45, cy]], C.line, { width: 1 });
      const ph = (amp, a, col, lab) => arrow(ctx, cx, cy, cx + amp * k * Math.cos(a), cy - amp * k * Math.sin(a), col, { label: lab, font: '12px sans-serif', width: 2 });
      ph(p.R * I0, th, C.cur, 'V_R'); ph(XL * I0, th + Math.PI / 2, C.comp, 'V_L'); ph(XC * I0, th - Math.PI / 2, C.vel, 'V_C'); 
      // 電源電圧 V と V_R がほとんど重なるとき（共振の近く）は、V の文字を先のほうへずらす
      const av = th + model.parts(p).phi, near = Math.abs(p.R * I0 * Math.cos(th) - p.V0 * Math.cos(av)) * k < 16 && Math.abs(p.R * I0 * Math.sin(th) - p.V0 * Math.sin(av)) * k < 16;
      ph(p.V0, av, C.force, near ? null : 'V');
      if (near) text(ctx, 'V', cx + (p.V0 * k + 32) * Math.cos(av), cy - (p.V0 * k + 32) * Math.sin(av), C.force, { align: 'center', base: 'middle' });
      text(ctx, '回転ベクトル（縦の成分が瞬間の値）', 10, 18, C.ink2, { font: '11px sans-serif' });
      const m = model.measures(p);
      const x0 = W * 0.62, slim = W < 480;   // 狭い画面では、見出しを短くし、説明を2行に分ける
      [['Z', `${fmt(m.Z)} Ω`], ['I₀', `${fmt(m.I0)} A`], [slim ? 'φ' : '位相の遅れ φ', `${fmt(m.phi)}°`], [slim ? 'f₀' : '共振周波数 f₀', `${fmt(m.f0)} Hz`]].forEach(([a, b2], i) => { text(ctx, a, x0, 50 + i * 24, C.ink2); text(ctx, b2, W - 12, 50 + i * 24, C.ink, { align: 'right' }); });
      const [w1, w2] = Math.abs(m.phi) < 1 ? ['共振：電流が最大', ''] : m.phi > 0 ? ['コイルの性質が強い', '（電流が遅れる）'] : [slim ? 'Cの性質が強い' : 'コンデンサーの性質が強い', '（電流が進む）'];
      (slim ? [w1, w2] : [w1 + w2]).forEach((t, i) => text(ctx, t, x0, 50 + 4 * 24 + 6 + i * 16, C.accent, { font: '11px sans-serif' }));
    },
  },
  // ---- v0.7.5（S2）：解説の図だけだったモデルを遊べるように、新しいシミュレーション
  'elm.hall': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, S = model.steady(p), q = model.quantitative(p);
      const Er = q.ok ? s.Er : 1, tau = q.ok ? s.tau : null;   // 近似を使えない条件では定常状態だけを描く
      const x0 = W * 0.1, x1 = W * 0.9, y0 = H * 0.3, y1 = H * 0.76, ym = (y0 + y1) / 2;
      // 板（y = 0 が下の面、y = w が上の面）
      ctx.fillStyle = C.paper; ctx.fillRect(x0, y0, x1 - x0, y1 - y0); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
      text(ctx, 'y = w', x1 + 4, y0 + 4, C.ink3, { font: '10px sans-serif' }); text(ctx, 'y = 0', x1 + 4, y1 + 4, C.ink3, { font: '10px sans-serif' });
      // 磁場（+z：・、−z：×）
      const sb = Math.sign(p.B);
      if (sb) for (let i = 0; i < 9; i++) for (let j = 0; j < 3; j++) {
        const x = x0 + (x1 - x0) * (i + 0.5) / 9, y = y0 + (y1 - y0) * (j + 0.5) / 3;
        if (sb > 0) { ctx.beginPath(); ctx.arc(x, y, 1.8, 0, 2 * Math.PI); ctx.fillStyle = C.ink3; ctx.fill(); }
        else { line(ctx, [[x - 3, y - 3], [x + 3, y + 3]], C.ink3, { width: 1 }); line(ctx, [[x - 3, y + 3], [x + 3, y - 3]], C.ink3, { width: 1 }); }
      }
      text(ctx, sb > 0 ? '・：磁場（裏から表の向き）' : sb < 0 ? '×：磁場（表から裏の向き）' : '磁場 0', 10, 18, C.ink2, { font: '11px sans-serif' });
      // 電流の向き
      const si = Math.sign(p.I);
      if (si) arrow(ctx, si > 0 ? x0 - 2 : x1 + 2, H * 0.2, si > 0 ? x0 + 70 : x1 - 70, H * 0.2, C.cur, { label: 'I', width: 2, font: 'italic 13px serif' });
      // 側面にたまる電荷（量は E_y/E_∞ に比例：定性的な表示）
      const qs = Math.sign(S.q), n = Math.round(10 * Math.min(1, Math.abs(Er)));
      if (S.collect) {
        const yc = S.collect === 'w' ? y0 : y1, yo = S.collect === 'w' ? y1 : y0;
        for (let k = 0; k < n; k++) {
          const x = x0 + (x1 - x0) * (k + 0.5) / 10;
          text(ctx, qs > 0 ? '+' : '−', x, yc + (S.collect === 'w' ? 12 : -4), qs > 0 ? '#d7463b' : '#3b6fd7', { align: 'center', font: 'bold 12px sans-serif' });
          text(ctx, qs > 0 ? '−' : '+', x, yo + (S.collect === 'w' ? -4 : 12), qs > 0 ? '#3b6fd7' : '#d7463b', { align: 'center', font: 'bold 12px sans-serif' });
        }
      }
      // キャリア（流れる向き v_x。時刻とともに右か左へ）
      const dir = Math.sign(S.vx) || 1, ph = ((tau ?? 0) * 0.35) % 1, shift = S.collect ? (S.collect === 'w' ? -1 : 1) * 0.12 * (y1 - y0) * (q.ok ? 1 - Math.exp(-(tau ?? 0)) : 1) * (1 - Math.min(1, Math.abs(Er))) : 0;
      for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) {
        const fx = ((i + 0.5) / 8 + dir * ph + 1) % 1, x = x0 + (x1 - x0) * fx, y = y0 + (y1 - y0) * (j ? 0.3 : 0.7) + shift;
        ctx.beginPath(); ctx.arc(x, y, 3.2, 0, 2 * Math.PI); ctx.fillStyle = qs > 0 ? '#d7463b' : '#3b6fd7'; ctx.globalAlpha = 0.55; ctx.fill(); ctx.globalAlpha = 1;
      }
      // 代表のキャリアにはたらく力：ローレンツ力 F_B と電場からの力 F_E
      const cx = (x0 + x1) / 2, Fb = S.FB, Fe = S.FE * Er, big = Math.max(Math.abs(Fb), 1e-300), L = (y1 - y0) * 0.34;
      ctx.beginPath(); ctx.arc(cx, ym, 7, 0, 2 * Math.PI); ctx.fillStyle = qs > 0 ? '#d7463b' : '#3b6fd7'; ctx.fill();
      text(ctx, qs > 0 ? '+' : '−', cx, ym + 1, '#fff', { align: 'center', base: 'middle', font: 'bold 11px sans-serif' });
      arrow(ctx, cx, ym, cx + dir * 34, ym, C.vel, { label: 'v', width: 2 });
      if (Fb) { arrow(ctx, cx - 10, ym, cx - 10, ym - Math.sign(Fb) * L, C.force, { width: 2 }); text(ctx, 'F_B', cx - 16, ym - Math.sign(Fb) * L * 0.7 + 4, C.force, { align: 'right', font: '11px sans-serif' }); }
      if (Math.abs(Fe) > 1e-3 * big) { const le = L * Math.abs(Fe) / big; arrow(ctx, cx + 10, ym, cx + 10, ym - Math.sign(Fe) * le, C.comp, { width: 2 }); if (le > 12) text(ctx, 'F_E', cx + 16, ym - Math.sign(Fe) * le * 0.7 + 4, C.comp, { font: '11px sans-serif' }); }
      const hi = S.high === 'w' ? '上の面（y = w）' : S.high === '0' ? '下の面（y = 0）' : '—';
      text(ctx, `電位の高い面：${hi}　V_H = ${fmt(S.VH)} V`, 10, H - 24, C.ink, { font: '12px sans-serif' });
      text(ctx, q.ok ? `t/τ_H = ${fmt(tau)}　E_y/E_∞ = ${fmt(Er)}（発展の近似）` : '定常状態（この条件では時間変化を出しません）', 10, H - 8, q.ok ? C.ink2 : C.force, { font: '11px sans-serif' });
      text(ctx, 'F_B：ローレンツ力　F_E：電場からの力', 10, 34, C.ink3, { font: '10px sans-serif' });
    },
  },
  'elm.lc': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, P = model.parts(p), sw = !!p.sw;
      const l = W * 0.12, r = W * (sw ? 0.62 : 0.58), tY = H * 0.2, bY = H * 0.68, my = (tY + bY) / 2;
      line(ctx, [[l, tY], [r, tY], [r, bY], [l, bY], [l, tY]], C.ink, { width: 1.6 });
      // C₁（左の縦の導線に、横向きの極板）
      const plate = (x, q, cap, label) => {
        ctx.fillStyle = C.card; ctx.fillRect(x - 20, my - 9, 40, 18);
        line(ctx, [[x - 20, my - 6], [x + 20, my - 6]], C.ink, { width: 2.6 }); line(ctx, [[x - 20, my + 6], [x + 20, my + 6]], C.ink, { width: 2.6 });
        const k = Math.round(5 * Math.min(1, Math.abs(q) / (P.A * 1e6 || 1)));
        for (let i = 0; i < k; i++) {
          text(ctx, q > 0 ? '+' : '−', x - 16 + i * 8, my - 10, q > 0 ? '#d7463b' : '#3b6fd7', { font: 'bold 11px sans-serif' });
          text(ctx, q > 0 ? '−' : '+', x - 16 + i * 8, my + 19, q > 0 ? '#3b6fd7' : '#d7463b', { font: 'bold 11px sans-serif' });
        }
        text(ctx, label, x + 24, my + 4, C.ink2, { font: '11px sans-serif' });
      };
      plate(l, s.q, P.C, 'C₁');
      // コイル（右の縦の導線）
      ctx.fillStyle = C.card; ctx.fillRect(r - 12, my - 34, 24, 68);
      ctx.save(); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.8; ctx.beginPath();
      for (let k = 0; k < 6; k++) ctx.arc(r, my - 30 + 10 * k + 5, 5, -Math.PI / 2, Math.PI / 2);
      ctx.stroke(); ctx.restore();
      text(ctx, 'L', r - 18, my + 4, C.ink2, { align: 'right', font: 'italic 13px serif' });
      // コイルの磁場（電流の大きさに比例）
      const ir = Math.abs(s.ir);
      if (ir > 0.02) { ctx.save(); ctx.globalAlpha = 0.15 + 0.5 * ir; ctx.strokeStyle = C.comp; ctx.lineWidth = 1.2;
        for (let k = 1; k <= 3; k++) { ctx.beginPath(); ctx.ellipse(r, my, 10 + 8 * k, 34 + 6 * k, 0, 0, 2 * Math.PI); ctx.stroke(); } ctx.restore(); }
      // C₂（スイッチ）
      if (sw) {
        const x2 = W * 0.84;
        line(ctx, [[r, tY], [x2, tY], [x2, my - 22]], C.ink, { width: 1.6 }); line(ctx, [[r, bY], [x2, bY], [x2, my + 9]], C.ink, { width: 1.6 });
        if (s.sw) line(ctx, [[x2, my - 22], [x2, my - 9]], C.ink, { width: 1.6 });
        else { line(ctx, [[x2, my - 22], [x2 + 12, my - 12]], C.ink, { width: 1.6 }); }
        plate(x2, s.q2, P.C2, '');
        text(ctx, s.sw ? 'C₂（つないだ）' : 'C₂', x2, tY - 8, C.ink2, { align: 'center', font: '11px sans-serif' });
      }
      // 電流（C₁ が放電する向きが正：上の導線を右へ）
      const k = Math.min(1, Math.abs(s.ir)), cxw = (l + r) / 2;
      if (k > 0.02) arrow(ctx, cxw - Math.sign(s.i) * 26, tY - 14, cxw + Math.sign(s.i) * 26, tY - 14, C.cur, { width: 1.4 + 2.6 * k, label: 'i', font: 'italic 13px serif' });
      // エネルギー（静電・磁気）の帯
      const bx = 10, bw = W - 20, by = H - 44, U = Math.max(s.U, 1e-300);
      ctx.fillStyle = C.vel; ctx.fillRect(bx, by, bw * s.UC / U, 12);
      ctx.fillStyle = C.comp; ctx.fillRect(bx + bw * s.UC / U, by, bw * s.UL / U, 12);
      ctx.strokeStyle = C.line; ctx.strokeRect(bx, by, bw, 12);
      text(ctx, `静電エネルギー ${fmt(s.UC)} μJ`, bx, by + 26, C.vel, { font: '11px sans-serif' });
      text(ctx, `磁気エネルギー ${fmt(s.UL)} μJ`, bx + bw, by + 26, C.comp, { font: '11px sans-serif', align: 'right' });
      text(ctx, `t/T = ${fmt(s.ph)}　q = ${fmt(s.q)} μC　i = ${fmt(s.i)} mA`, 10, 16, C.ink2, { font: '11px sans-serif' });
    },
  },
  'elm.generator': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, P = model.parts(p), narrow = W < 520;
      const cx = narrow ? W * 0.31 : W * 0.34, cy = H * 0.5, R = Math.min(narrow ? W * 0.19 : W * 0.2, H * 0.3);
      // 磁石（N：左、S：右）と磁場
      const mw = narrow ? 16 : 22, mh = R * 2.2, mg = narrow ? 18 : 26;
      ctx.fillStyle = '#d7463b'; ctx.globalAlpha = 0.8; ctx.fillRect(cx - R - mg - mw, cy - mh / 2, mw, mh);
      ctx.fillStyle = '#3b6fd7'; ctx.fillRect(cx + R + mg, cy - mh / 2, mw, mh); ctx.globalAlpha = 1;
      text(ctx, 'N', cx - R - mg - mw / 2, cy + 5, '#fff', { align: 'center', font: 'bold 14px sans-serif' });
      text(ctx, 'S', cx + R + mg + mw / 2, cy + 5, '#fff', { align: 'center', font: 'bold 14px sans-serif' });
      for (let k = -2; k <= 2; k++) arrow(ctx, cx - R - mg + 6, cy + k * R * 0.42, cx + R + mg - 6, cy + k * R * 0.42, C.line, { width: 1, head: 6 });
      text(ctx, 'B', cx + R + 14, cy - R * 0.84 - 6, C.ink3, { font: 'italic 13px serif' });
      // コイル（回転軸は紙面に垂直。コイルの面は線分、法線 n）
      const th = s.th * Math.PI / 180, ux = -Math.sin(th), uy = Math.cos(th);
      const ax = cx + R * ux, ay = cy - R * uy, bx = cx - R * ux, by = cy + R * uy;
      ctx.beginPath(); ctx.arc(cx, cy, R, 0, 2 * Math.PI); ctx.strokeStyle = C.line; ctx.setLineDash([3, 4]); ctx.stroke(); ctx.setLineDash([]);
      line(ctx, [[ax, ay], [bx, by]], C.ink, { width: 4 });
      arrow(ctx, cx, cy, cx + 0.62 * R * Math.cos(th), cy - 0.62 * R * Math.sin(th), C.accent, { width: 1.6, label: 'n', dash: [4, 3], font: 'italic 13px serif' });
      // コイルの辺の電流（・：紙面から出る、×：入る）。正の電流は +u の辺で表向き
      const sI = Math.sign(s.I), side = (x, y, out) => {
        ctx.beginPath(); ctx.arc(x, y, 8, 0, 2 * Math.PI); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = C.cur; ctx.lineWidth = 1.6; ctx.stroke();
        if (!sI) return;
        if (out) { ctx.beginPath(); ctx.arc(x, y, 2.4, 0, 2 * Math.PI); ctx.fillStyle = C.cur; ctx.fill(); }
        else { line(ctx, [[x - 4, y - 4], [x + 4, y + 4]], C.cur, { width: 1.6 }); line(ctx, [[x - 4, y + 4], [x + 4, y - 4]], C.cur, { width: 1.6 }); }
      };
      side(ax, ay, sI > 0); side(bx, by, sI < 0);
      // 辺が磁場から受ける力（+u の辺に I l B の +y 向き）：回転を妨げる
      const f = s.I / (P.I0 || 1), Lf = R * 0.55 * Math.abs(f);
      if (Lf > 2) { arrow(ctx, ax, ay, ax, ay - Math.sign(f) * Lf, C.force, { width: 2, label: 'F', font: 'italic 12px serif' }); arrow(ctx, bx, by, bx, by + Math.sign(f) * Lf, C.force, { width: 2 }); }
      // 回転の向き（反時計回り）
      ctx.save(); ctx.strokeStyle = C.vel; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(cx, cy, R + 12, -0.35 * Math.PI, -0.15 * Math.PI); ctx.stroke(); ctx.restore();
      const ea = -0.35 * Math.PI; arrow(ctx, cx + (R + 12) * Math.cos(ea + 0.12), cy + (R + 12) * Math.sin(ea + 0.12), cx + (R + 12) * Math.cos(ea - 0.03), cy + (R + 12) * Math.sin(ea - 0.03), C.vel, { width: 1.6, head: 8 });
      text(ctx, 'ω', cx + (R + 24) * Math.cos(-0.25 * Math.PI), cy + (R + 24) * Math.sin(-0.25 * Math.PI), C.vel, { font: 'italic 14px serif', align: 'center' });
      // 数値
      const tx = narrow ? W * 0.67 : W * 0.66, rows = [['θ', `${fmt(s.th)}°`], ['NΦ', `${fmt(s.NPhi)} Wb`], ['V', `${fmt(s.emf)} V`], ['I', `${fmt(s.I)} A`], ['M', `${fmt(s.torque)} N·m`], ['VI', `${fmt(s.P)} W`], ['Mω', `${fmt(s.Pm)} W`]];
      rows.forEach(([a, b], i) => { text(ctx, a, tx, 40 + i * 20, C.ink2, { font: 'italic 12px serif' }); text(ctx, b, W - 10, 40 + i * 20, C.ink, { align: 'right', font: '12px sans-serif' }); });
      (narrow ? ['Mω = VI', '（回す仕事率＝電力）'] : ['外から回す仕事率 Mω = 発電の電力 VI']).forEach((t, i) => text(ctx, t, tx, 40 + 7 * 20 + 4 + i * 15, C.accent, { font: '11px sans-serif' }));
      text(ctx, '・×：コイルの辺の電流　F：辺が磁場から受ける力', 10, H - 8, C.ink3, { font: '10px sans-serif' });
      text(ctx, `V = NBSω sin ωt（最大 ${fmt(P.V0)} V）`, 10, 16, C.ink2, { font: '11px sans-serif' });
    },
  },
  'elm.transformer': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, P = model.parts(p);
      const kx0 = W * 0.3, kx1 = W * 0.7, ky0 = H * 0.2, ky1 = H * 0.72, th = Math.max(14, W * 0.04);
      // 鉄心
      ctx.fillStyle = C.ink3; ctx.globalAlpha = 0.35; ctx.fillRect(kx0, ky0, kx1 - kx0, ky1 - ky0); ctx.globalAlpha = 1;
      ctx.fillStyle = C.card; ctx.fillRect(kx0 + th, ky0 + th, kx1 - kx0 - 2 * th, ky1 - ky0 - 2 * th);
      ctx.strokeStyle = C.ink2; ctx.lineWidth = 1; ctx.strokeRect(kx0, ky0, kx1 - kx0, ky1 - ky0); ctx.strokeRect(kx0 + th, ky0 + th, kx1 - kx0 - 2 * th, ky1 - ky0 - 2 * th);
      // 鉄心の磁束（向きと大きさ）：時計回りを正
      const fr = s.Phi / (P.Phi0 * 1e3 || 1), a = Math.abs(fr);
      if (a > 0.03) {
        const m = th / 2, sg = Math.sign(fr), col = C.comp;
        ctx.save(); ctx.globalAlpha = 0.25 + 0.75 * a;
        arrow(ctx, (kx0 + kx1) / 2 - sg * 20, ky0 + m, (kx0 + kx1) / 2 + sg * 20, ky0 + m, col, { width: 2, head: 7 });
        arrow(ctx, (kx0 + kx1) / 2 + sg * 20, ky1 - m, (kx0 + kx1) / 2 - sg * 20, ky1 - m, col, { width: 2, head: 7 });
        ctx.restore();
        text(ctx, 'Φ', (kx0 + kx1) / 2, ky0 - 4, col, { align: 'center', font: 'italic 13px serif' });
      }
      // コイル（巻き数の比を、描く巻きの数で）
      const coil = (x, n, col) => { const top = ky0 + th + 6, h = ky1 - ky0 - 2 * th - 12; for (let k = 0; k < n; k++) { const y = top + h * (k + 0.5) / n; ctx.beginPath(); ctx.ellipse(x, y, th * 0.8, Math.min(5, h / n / 2.2), 0, 0, 2 * Math.PI); ctx.strokeStyle = col; ctx.lineWidth = 1.6; ctx.stroke(); } };
      const n1 = 6, n2 = Math.max(1, Math.min(24, Math.round(6 * p.n)));
      coil(kx0 + th / 2, n1, C.cur); coil(kx1 - th / 2, n2, C.vel);
      // 1次側：交流電源、2次側：負荷
      const lx = W * 0.08, rx = W * 0.92, yt = ky0 + th + 6, yb = ky1 - th - 6;
      line(ctx, [[kx0 + th / 2 - th * 0.8, yt], [lx, yt], [lx, yb], [kx0 + th / 2 - th * 0.8, yb]], C.ink, { width: 1.4 });
      line(ctx, [[kx1 - th / 2 + th * 0.8, yt], [rx, yt], [rx, yb], [kx1 - th / 2 + th * 0.8, yb]], C.ink, { width: 1.4 });
      const ym = (yt + yb) / 2;
      ctx.beginPath(); ctx.arc(lx, ym, 13, 0, 2 * Math.PI); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.4; ctx.stroke();
      text(ctx, '〜', lx, ym + 5, C.ink, { align: 'center', font: '13px sans-serif' });
      ctx.fillStyle = C.card; ctx.fillRect(rx - 8, ym - 20, 16, 40); ctx.strokeStyle = C.ink; ctx.strokeRect(rx - 7, ym - 18, 14, 36);
      text(ctx, 'R', rx - 12, ym + 4, C.ink2, { align: 'right', font: 'italic 13px serif' });
      // 電流（瞬間の値の向きと大きさ）
      const i1m = Math.SQRT2 * P.I1 || 1, i2m = Math.SQRT2 * P.I2 || 1;
      const cur = (x, i, im, col, lab, toRight) => { const k = Math.min(1, Math.abs(i) / im); if (k < 0.03) return; const d = Math.sign(i) * (toRight ? 1 : -1); arrow(ctx, x - d * 16, yt - 12, x + d * 16, yt - 12, col, { width: 1.2 + 2.4 * k, label: lab, font: 'italic 12px serif' }); };
      cur((lx + kx0) / 2, s.i1, i1m, C.cur, 'i₁', true); cur((kx1 + rx) / 2, s.i2, i2m, C.vel, 'i₂', true);
      text(ctx, `N₂/N₁ = ${fmt(p.n)}`, W / 2, H * 0.12, C.ink, { align: 'center', font: 'bold 12px sans-serif' });
      text(ctx, '1次', (lx + kx0) / 2, yb + 20, C.cur, { align: 'center', font: '11px sans-serif' }); text(ctx, '2次', (kx1 + rx) / 2, yb + 20, C.vel, { align: 'center', font: '11px sans-serif' });
      text(ctx, `v₁ = ${fmt(s.v1)} V　v₂ = ${fmt(s.v2)} V`, 10, H - 26, C.ink2, { font: '11px sans-serif' });
      text(ctx, `電力 v₁i₁ = ${fmt(s.p1)} W ＝ v₂i₂ = ${fmt(s.p2)} W`, 10, H - 9, C.accent, { font: '11px sans-serif' });
    },
  },
  'elm.capacitor': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, on = p.mode >= 0.5, proc = Math.round(p.proc);
      const dmax = Math.max(p.d0, proc === 0 ? p.d1 : p.d0), gapPx = (H * 0.46) * s.d / dmax;
      const px0 = W * 0.34, px1 = W * 0.86, cy = H * 0.5, yT = cy - gapPx / 2, yB = cy + gapPx / 2, Lp = px1 - px0;
      // 誘電体（左から差しこむ。割合 x）
      if (proc === 1 && s.x > 0) {
        const xr = px0 + Lp * s.x;
        ctx.fillStyle = C.cur; ctx.globalAlpha = 0.18; ctx.fillRect(px0 - Lp * 0, yT + 3, xr - px0, gapPx - 6); ctx.globalAlpha = 1;
        ctx.strokeStyle = C.cur; ctx.lineWidth = 1; ctx.strokeRect(px0, yT + 3, xr - px0, gapPx - 6);
        // 誘電分極の電荷（表面）
        for (let x = px0 + 8; x < xr - 4; x += 16) { text(ctx, '−', x, yT + 14, '#3b6fd7', { align: 'center', font: '10px sans-serif' }); text(ctx, '+', x, yB - 6, '#d7463b', { align: 'center', font: '10px sans-serif' }); }
        text(ctx, `誘電体 ε_r = ${fmt(p.er)}`, px0 + 4, yB + 30, C.cur, { font: '11px sans-serif' });
      }
      // 電気力線（電場は誘電体の部分も空気の部分も同じ。間隔で E の大きさ）
      const E0 = model.state(p, 0).E, nE = Math.max(2, Math.round(10 * s.E / Math.max(E0, 1e-12)));
      for (let k = 0; k < Math.min(nE, 30); k++) { const x = px0 + Lp * (k + 0.5) / Math.min(nE, 30); if (gapPx > 14) arrow(ctx, x, yT + 3, x, yB - 3, C.ink3, { width: 1, head: 5 }); }
      // 極板と電荷（面密度：誘電体の部分は ε_r 倍）
      ctx.fillStyle = C.ink; ctx.fillRect(px0, yT - 5, Lp, 5); ctx.fillRect(px0, yB, Lp, 5);
      const sig0 = s.Q / Math.max(model.state(p, 0).Q, 1e-12);
      const marks = (x0, x1, dens) => { const n = Math.max(0, Math.round((x1 - x0) / Lp * 12 * dens)); for (let k = 0; k < Math.min(n, 60); k++) { const x = x0 + (x1 - x0) * (k + 0.5) / n; text(ctx, '+', x, yT - 8, '#d7463b', { align: 'center', font: 'bold 11px sans-serif' }); text(ctx, '−', x, yB + 17, '#3b6fd7', { align: 'center', font: 'bold 11px sans-serif' }); } };
      const xr = proc === 1 ? px0 + Lp * s.x : px0, cAir = 1 / (1 + (p.er - 1) * (proc === 1 ? s.x : 0));
      if (proc === 1) { marks(px0, xr, sig0 * p.er * cAir); marks(xr, px1, sig0 * cAir); } else marks(px0, px1, sig0);
      // 電池とスイッチ
      const bx = W * 0.12;
      line(ctx, [[px0, yT - 2], [bx, yT - 2], [bx, cy - 22]], C.ink, { width: 1.4 }); line(ctx, [[px0, yB + 2], [bx, yB + 2], [bx, cy + 8]], C.ink, { width: 1.4 });
      line(ctx, [[bx - 14, cy - 4], [bx + 14, cy - 4]], C.ink, { width: 1.8 }); line(ctx, [[bx - 7, cy + 4], [bx + 7, cy + 4]], C.ink, { width: 4 }); line(ctx, [[bx, cy + 4], [bx, cy + 8]], C.ink, { width: 1.4 });
      if (on) line(ctx, [[bx, cy - 22], [bx, cy - 4]], C.ink, { width: 1.4 }); else line(ctx, [[bx, cy - 22], [bx + 12, cy - 10]], C.ink, { width: 1.4 });
      text(ctx, `${fmt(p.V)} V`, bx + 16, cy + 6, C.ink2, { font: '11px sans-serif' });
      text(ctx, on ? '電池につないだまま（V 一定）' : '電池から切りはなした（Q 一定）', 10, 16, on ? C.accent : C.force, { font: 'bold 12px sans-serif' });
      // 外力（ゆっくり動かす。動かす向きが正）
      const big = Math.max(...tr.obs.F.map(Math.abs), 1e-300), kf = Math.abs(s.F) / big;
      if (proc === 0 && p.d1 !== p.d0 && kf > 0.02) { const up = p.d1 > p.d0; arrow(ctx, (px0 + px1) / 2, yT - 18, (px0 + px1) / 2, yT - 18 - (up ? 1 : -1) * (6 + 26 * kf), C.force, { width: 2, label: up ? '外力' : '', font: '11px sans-serif' }); if (!up) text(ctx, '外力（引き合う力に逆らって支える）', px0, yT - 50, C.force, { font: '10px sans-serif' }); }
      if (proc === 1 && p.er > 1 && s.x > 0 && s.x < 1) arrow(ctx, px0 + Lp * s.x - 4, cy, px0 + Lp * s.x - 4 - (10 + 30 * kf), cy, C.force, { width: 2, label: '外力', font: '11px sans-serif' });
      const rows = [`d = ${fmt(s.d)} mm`, `C = ${fmt(s.C)} pF`, `Q = ${fmt(s.Q)} nC`, `V = ${fmt(s.Vc)} V`, `U = ${fmt(s.U)} nJ`];
      rows.forEach((t, i) => text(ctx, t, 10, 40 + i * 17, C.ink2, { font: '11px sans-serif' }));
      const sg = (v) => (v < 0 ? `(${fmt(v)})` : fmt(v));
      text(ctx, `ΔU = W_外 + W_電池：${fmt(s.U - model.state(p, 0).U)} = ${sg(s.Wext)} + ${sg(s.Wb)} [nJ]`, 10, H - 8, C.ink2, { font: '11px sans-serif' });
    },
  },
  'elm.wheatstone': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, cx = W * 0.5, w = Math.min(W * 0.3, 150), top = H * 0.17, bot = H * 0.8, my = (top + bot) / 2;
      const A = [cx, top], B = [cx, bot], Cn = [cx - w, my], D = [cx + w, my];
      const Imax = Math.max(...tr.obs.I.map(Math.abs), 1e-12);
      const edge = (P0, P1, label, I, variable) => {
        line(ctx, [P0, P1], C.ink, { width: 1.4 });
        const mx = (P0[0] + P1[0]) / 2, my2 = (P0[1] + P1[1]) / 2, ang = Math.atan2(P1[1] - P0[1], P1[0] - P0[0]);
        ctx.save(); ctx.translate(mx, my2); ctx.rotate(ang); ctx.fillStyle = C.card; ctx.fillRect(-18, -7, 36, 14); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.5; ctx.strokeRect(-18, -7, 36, 14); ctx.restore();
        if (variable) arrow(ctx, mx - 20, my2 + 16, mx + 20, my2 - 16, C.accent, { width: 1.4, head: 6 });
        // 名前は枝の外側、電流の矢印は内側に（重ならないように）
        const ox0 = mx - cx, oy0 = my2 - my, oL = Math.hypot(ox0, oy0) || 1, nx = ox0 / oL, ny = oy0 / oL;
        text(ctx, label, mx + nx * 30, my2 + ny * 22 + 4, C.ink2, { align: nx < 0 ? 'right' : 'left', font: '11px sans-serif' });
        // 電流の向き（A→B が正）
        const k = Math.min(1, Math.abs(I) / Imax);
        if (k > 0.02) { const sg = Math.sign(I), ux = (P1[0] - P0[0]), uy = (P1[1] - P0[1]); const ox = -nx * 13, oy = -ny * 13;
          const a0 = [P0[0] + ux * 0.18 + ox, P0[1] + uy * 0.18 + oy], a1 = [P0[0] + ux * 0.32 + ox, P0[1] + uy * 0.32 + oy];
          arrow(ctx, sg > 0 ? a0[0] : a1[0], sg > 0 ? a0[1] : a1[1], sg > 0 ? a1[0] : a0[0], sg > 0 ? a1[1] : a0[1], C.cur, { width: 1 + 2.5 * k, head: 7 }); }
      };
      edge(A, Cn, 'R₁', s.I1); edge(Cn, B, 'R₂', s.I2); edge(A, D, `R₃ = ${fmt(s.R3)} Ω`, s.I3, true); edge(D, B, 'R_x', s.Ix);
      // 検流計（C–D）
      const gx = cx, IGm = Math.max(...tr.obs.IG.map(Math.abs), 1e-12), defl = Math.max(-1, Math.min(1, s.IG / IGm));
      line(ctx, [Cn, [gx - 16, my]], C.ink, { width: 1.4 }); line(ctx, [[gx + 16, my], D], C.ink, { width: 1.4 });
      ctx.beginPath(); ctx.arc(gx, my, 16, 0, 2 * Math.PI); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.5; ctx.stroke();
      const na = -Math.PI / 2 + defl * 0.9; line(ctx, [[gx, my + 8], [gx + 13 * Math.cos(na), my + 8 + 13 * Math.sin(na) * 1.1]], Math.abs(s.IG) < 1e-3 * IGm ? C.good : C.force, { width: 1.8 });
      text(ctx, 'G', gx, my - 20, C.ink2, { align: 'center', font: 'bold 11px sans-serif' });
      // 電池（A と B を外側の導線で）
      const ex = cx - w - 40;
      line(ctx, [A, [cx, top - 16], [ex, top - 16], [ex, my - 10]], C.ink, { width: 1.4 }); line(ctx, [B, [cx, bot + 16], [ex, bot + 16], [ex, my + 10]], C.ink, { width: 1.4 });
      line(ctx, [[ex - 12, my - 4], [ex + 12, my - 4]], C.ink, { width: 1.8 }); line(ctx, [[ex - 6, my + 4], [ex + 6, my + 4]], C.ink, { width: 4 });
      line(ctx, [[ex, my - 10], [ex, my - 4]], C.ink, { width: 1.4 }); line(ctx, [[ex, my + 4], [ex, my + 10]], C.ink, { width: 1.4 });
      text(ctx, 'E', ex - 16, my + 4, C.ink2, { align: 'right', font: 'italic 13px serif' });
      for (const [P0, n, dx, dy] of [[A, 'A', 8, -4], [B, 'B', 8, 14], [Cn, 'C', -6, -10], [D, 'D', 6, -10]]) { ctx.beginPath(); ctx.arc(P0[0], P0[1], 3, 0, 2 * Math.PI); ctx.fillStyle = C.ink; ctx.fill(); text(ctx, n, P0[0] + dx, P0[1] + dy, C.ink, { font: 'bold 11px sans-serif', align: dx < 0 ? 'right' : 'left' }); }
      const m = model.measures(p), bal = Math.abs(s.IG) < 2e-3 * IGm;
      text(ctx, `I_G = ${fmt(s.IG)} mA（C→D が正）`, 10, 16, bal ? C.good : C.ink, { font: '12px sans-serif' });
      text(ctx, bal ? 'つり合い：R₁R_x = R₂R₃（C と D が同じ電位）' : `つり合うのは R₃ = R₁R_x/R₂ = ${fmt(m.Rbal)} Ω`, 10, H - 8, bal ? C.good : C.ink2, { font: '11px sans-serif' });
    },
  },
};

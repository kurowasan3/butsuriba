// 力学のシミュレーションの描画。モデルの状態（SI）を読んで絵にするだけで、物理の計算はしない。
// 各描画器：bounds(p, trace) → 世界座標の範囲、draw(ctx, V, state, p, trace, C) → 1コマ描く
import { arrow, line, text, fmt } from './draw.js';
import { LENGTH as INCLINE_L } from '../models/mechanics/incline.js';
import { X1, X2, W as CART_W } from '../models/mechanics/collision.js';
import { R as EARTH_R } from '../models/mechanics/gravitation.js';
import { R as C2D_R, M1 as C2D_M1 } from '../models/mechanics/collision2d.js';
import { GAP as GAP_C } from '../models/mechanics/coupled.js';
import { L as RIGID_L, M as RIGID_M } from '../models/mechanics/rigid.js';
import { ticks } from '../plot/ticks.js';
export const FILE_VERSION = '0.7.2';

const range = (a) => [Math.min(...a), Math.max(...a)];
// 軌跡のうち時刻 t までの点
const upto = (trace, t, fx, fy) => { const out = []; for (let i = 0; i < trace.t.length && trace.t[i] <= t; i++) out.push([fx(trace.states[i]), fy(trace.states[i])]); return out; };
// ばね（画面の座標 x0 → x1、高さ y のジグザグ）
const spring = (ctx, x0, x1, y, color, n = 10, amp = 6) => {
  const pts = [[x0, y]], a = x0 + 4, b = x1 - 4;
  for (let i = 1; i < 2 * n; i++) pts.push([a + (b - a) * i / (2 * n), y + (i % 2 ? -amp : amp)]);
  pts.push([b, y], [x1, y]);
  line(ctx, pts, color, { width: 1.5 });
};

export const RENDERERS = {
  'mech.projectile': {
    bounds(p, tr) {
      const [x0, x1] = range(tr.obs.x), [, y1] = range(tr.obs.y);
      const w = Math.max(x1 - x0, 1), h = Math.max(y1, 0.5);
      return { xmin: Math.min(0, x0) - 0.08 * w - (p.h0 > 0 ? 0.12 * w : 0), xmax: x1 + 0.12 * w, ymin: -0.08 * h, ymax: h * 1.25 };
    },
    draw(ctx, V, s, p, tr, C) {
      const b = V.b;
      line(ctx, [[V.X(b.xmin), V.Y(0)], [V.X(b.xmax), V.Y(0)]], C.ink2, { width: 2 });
      if (p.h0 > 0) line(ctx, [[V.X(b.xmin), V.Y(p.h0)], [V.X(0), V.Y(p.h0)], [V.X(0), V.Y(0)]], C.ink2, { width: 2, fill: C.line });
      line(ctx, tr.states.map(q => [V.X(q.x), V.Y(q.y)]), C.ink3, { width: 1, dash: [4, 4] });
      line(ctx, upto(tr, s.t, q => V.X(q.x), q => V.Y(q.y)), C.accent, { width: 2 });
      const k = 0.2 * (b.xmax - b.xmin) / Math.max(p.v0, 1e-9) * V.s;   // 速さ → 画面の長さ
      const X = V.X(s.x), Y = V.Y(s.y);
      arrow(ctx, X, Y, X + s.vx * k, Y, C.comp, { dash: [5, 4], width: 1.8, label: 'vx' });
      arrow(ctx, X, Y, X, Y - s.vy * k, C.comp, { dash: [5, 4], width: 1.8, label: 'vy' });
      arrow(ctx, X, Y, X + s.vx * k, Y - s.vy * k, C.vel, { label: 'v' });
      ctx.beginPath(); ctx.arc(X, Y, 7, 0, 2 * Math.PI); ctx.fillStyle = C.accent; ctx.fill();
    },
  },
  'mech.incline': {
    bounds(p) {
      const H = INCLINE_L * Math.sin(p.theta), Wd = INCLINE_L * Math.cos(p.theta);
      return { xmin: -0.9, xmax: Wd + 0.6, ymin: -0.3, ymax: H + 1.3 };
    },
    draw(ctx, V, s, p, tr, C) {
      const c = Math.cos(p.theta), sn = Math.sin(p.theta), H = INCLINE_L * sn, Wd = INCLINE_L * c;
      line(ctx, [[V.X(0), V.Y(H)], [V.X(Wd), V.Y(0)], [V.X(0), V.Y(0)]], C.ink2, { width: 2, close: true, fill: C.line });
      line(ctx, [[V.X(-0.9), V.Y(0)], [V.X(Wd + 0.6), V.Y(0)]], C.ink2, { width: 2 });
      // 物体：斜面に沿って上端から s だけ下った位置（底辺の中央）
      const bw = 0.5, bh = 0.32, cx = 0.35 + s.s * (INCLINE_L - 0.7) / INCLINE_L;
      const px = cx * c, py = H - cx * sn;
      ctx.save(); ctx.translate(V.X(px), V.Y(py)); ctx.rotate(p.theta);
      ctx.fillStyle = C.card; ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6;
      ctx.fillRect(-bw / 2 * V.s, -bh * V.s, bw * V.s, bh * V.s); ctx.strokeRect(-bw / 2 * V.s, -bh * V.s, bw * V.s, bh * V.s);
      ctx.restore();
      // 物体の中心から力の矢印（重力 mg を 1.1 m に）
      const nx = sn, ny = c;   // 斜面から外向きの法線
      const ox = V.X(px + nx * bh / 2), oy = V.Y(py + ny * bh / 2), k = 1.1 / (p.m * p.g) * V.s;
      arrow(ctx, ox, oy, ox, oy + p.m * p.g * k, C.force, { label: 'mg' });
      arrow(ctx, ox, oy, ox + s.N * nx * k, oy - s.N * ny * k, C.force, { label: 'N' });
      arrow(ctx, ox, oy, ox - s.f * c * k, oy - s.f * sn * k, C.force, { label: s.sliding ? "f'" : 'f' });
      text(ctx, s.sliding ? '滑っている（動摩擦力）' : '静止している（静止摩擦力）', 10, 18, s.sliding ? C.force : C.good, { font: 'bold 12px -apple-system, sans-serif' });
    },
  },
  'mech.spring': {
    bounds(p) { const A = Math.max(p.A, 0.05); return { xmin: -0.75, xmax: A + 0.4, ymin: -0.12, ymax: 0.3 }; },
    draw(ctx, V, s, p, tr, C) {
      const L0 = 0.6, wall = -L0, bw = 0.16, bh = 0.16;
      line(ctx, [[V.X(wall), V.Y(0.28)], [V.X(wall), V.Y(0)], [V.X(p.A + 0.4), V.Y(0)]], C.ink2, { width: 2 });
      line(ctx, [[V.X(0), V.Y(0.27)], [V.X(0), V.Y(-0.05)]], C.ink3, { width: 1, dash: [4, 4] });
      text(ctx, '自然長', V.X(0), V.Y(-0.1), C.ink3, { align: 'center' });
      // ばね：壁から物体の左端まで（x = 物体の左端の変位）
      const x0 = wall, x1 = s.x, y = bh / 2, n = 12, pts = [[V.X(x0), V.Y(y)]];
      for (let i = 1; i < 2 * n; i++) pts.push([V.X(x0 + 0.03 + (x1 - x0 - 0.06) * i / (2 * n)), V.Y(y + (i % 2 ? 0.035 : -0.035))]);
      pts.push([V.X(x1), V.Y(y)]);
      line(ctx, pts, C.ink, { width: 1.6 });
      ctx.fillStyle = C.card; ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6;
      ctx.fillRect(V.X(x1), V.Y(bh), bw * V.s, bh * V.s); ctx.strokeRect(V.X(x1), V.Y(bh), bw * V.s, bh * V.s);
      const k = 0.18 / (p.k * Math.max(p.A, 0.01)) * V.s;
      const cx = V.X(x1 + bw / 2), cy = V.Y(bh / 2);
      arrow(ctx, cx, cy, cx - p.k * s.x * k, cy, C.force, { label: 'F = −kx' });
    },
  },
  'mech.pendulum': {
    bounds(p) { const l = p.l, top = Math.max(0.15 * l, -l * Math.cos(p.theta0) + 0.15 * l); return { xmin: -1.15 * l, xmax: 1.15 * l, ymin: -1.15 * l, ymax: top }; },
    draw(ctx, V, s, p, tr, C) {
      const l = p.l;
      line(ctx, [[V.X(-0.25 * l), V.Y(0)], [V.X(0.25 * l), V.Y(0)]], C.ink2, { width: 3 });
      line(ctx, [[V.X(0), V.Y(0)], [V.X(0), V.Y(-l * 1.08)]], C.ink3, { width: 1, dash: [4, 4] });
      ctx.save(); ctx.beginPath(); ctx.strokeStyle = C.ink3; ctx.setLineDash([2, 4]);
      ctx.arc(V.X(0), V.Y(0), l * V.s, Math.PI / 2 - p.theta0, Math.PI / 2 + p.theta0); ctx.stroke(); ctx.restore();
      line(ctx, [[V.X(0), V.Y(0)], [V.X(s.x), V.Y(s.y)]], C.ink, { width: 1.5 });
      const X = V.X(s.x), Y = V.Y(s.y);
      // 重力の接線成分（振動の中心向きの復元力）
      const k = 0.35 * l * V.s, ft = -Math.sin(s.theta);
      arrow(ctx, X, Y, X + ft * Math.cos(s.theta) * k, Y - ft * Math.sin(s.theta) * k, C.force, { label: 'mg sinθ' });
      ctx.beginPath(); ctx.arc(X, Y, 10, 0, 2 * Math.PI); ctx.fillStyle = C.accent; ctx.fill();
      text(ctx, `θ = ${(s.theta * 180 / Math.PI).toFixed(1)}°`, 10, 18, C.ink2);
    },
  },
  'mech.collision': {
    bounds() { return { xmin: -2.4, xmax: 2.4, ymin: -0.3, ymax: 0.85 }; },
    draw(ctx, V, s, p, tr, C) {
      line(ctx, [[V.X(-2.4), V.Y(0)], [V.X(2.4), V.Y(0)]], C.ink2, { width: 2 });
      const h = 0.3, k = 0.16 * V.s;
      for (const [x, v, m, name, col] of [[s.x1, s.v1, p.m1, '1', C.accent], [s.x2, s.v2, p.m2, '2', C.force]]) {
        const hh = h * (0.7 + 0.3 * Math.min(2, Math.sqrt(m)) / 1.4);
        ctx.fillStyle = C.card; ctx.strokeStyle = col; ctx.lineWidth = 2;
        ctx.fillRect(V.X(x - CART_W / 2), V.Y(hh), CART_W * V.s, hh * V.s); ctx.strokeRect(V.X(x - CART_W / 2), V.Y(hh), CART_W * V.s, hh * V.s);
        text(ctx, `${name}（${fmt(m)} kg）`, V.X(x), V.Y(hh / 2), col, { align: 'center', base: 'middle', font: 'bold 11px -apple-system, sans-serif' });
        if (Math.abs(v) > 1e-9) arrow(ctx, V.X(x), V.Y(hh + 0.18), V.X(x) + v * k, V.Y(hh + 0.18), col, { label: `${fmt(v)} m/s`, font: '12px -apple-system, sans-serif' });
      }
      text(ctx, s.hit ? '衝突後' : '衝突前', 10, 18, C.ink2, { font: 'bold 12px -apple-system, sans-serif' });
    },
  },
  'mech.circular': {
    bounds(p) { const r = p.r * 1.45; return { xmin: -r, xmax: r, ymin: -r, ymax: r }; },
    draw(ctx, V, s, p, tr, C) {
      ctx.save(); ctx.beginPath(); ctx.strokeStyle = C.ink3; ctx.setLineDash([4, 4]); ctx.arc(V.X(0), V.Y(0), p.r * V.s, 0, 2 * Math.PI); ctx.stroke(); ctx.restore();
      ctx.beginPath(); ctx.arc(V.X(0), V.Y(0), 3, 0, 2 * Math.PI); ctx.fillStyle = C.ink; ctx.fill();
      line(ctx, [[V.X(0), V.Y(0)], [V.X(s.x), V.Y(s.y)]], C.ink3, { width: 1 });
      const X = V.X(s.x), Y = V.Y(s.y), kv = 0.4 * p.r / p.v * V.s, ka = 0.4 * p.r / (p.v * p.v / p.r) * V.s;
      arrow(ctx, X, Y, X + s.vx * kv, Y - s.vy * kv, C.vel, { label: 'v' });
      arrow(ctx, X, Y, X + s.ax * ka, Y - s.ay * ka, C.force, { label: 'a' });
      ctx.beginPath(); ctx.arc(X, Y, 8, 0, 2 * Math.PI); ctx.fillStyle = C.accent; ctx.fill();
    },
  },
  'mech.gravitation': {
    bounds(p, tr) {
      const m = Math.max(...tr.obs.x.map(Math.abs), ...tr.obs.y.map(Math.abs), EARTH_R) * 1.12;
      return { xmin: -m, xmax: m, ymin: -m, ymax: m };
    },
    draw(ctx, V, s, p, tr, C) {
      ctx.beginPath(); ctx.arc(V.X(0), V.Y(0), EARTH_R * V.s, 0, 2 * Math.PI); ctx.fillStyle = '#3f7fd6'; ctx.fill();
      text(ctx, '地球', V.X(0), V.Y(0), '#fff', { align: 'center', base: 'middle', font: 'bold 12px -apple-system, sans-serif' });
      line(ctx, tr.states.map(q => [V.X(q.x), V.Y(q.y)]), C.ink3, { width: 1, dash: [3, 4] });
      line(ctx, upto(tr, s.t, q => V.X(q.x), q => V.Y(q.y)), C.accent, { width: 1.8 });
      const X = V.X(s.x), Y = V.Y(s.y), v0 = Math.hypot(tr.states[0].vx, tr.states[0].vy), k = 0.25 * (V.b.xmax - V.b.xmin) / v0 * V.s * 0.5;
      arrow(ctx, X, Y, X + s.vx * k, Y - s.vy * k, C.vel, { label: 'v' });
      const r = Math.hypot(s.x, s.y), ka = 0.12 * (V.b.xmax - V.b.xmin) * V.s / r;
      arrow(ctx, X, Y, X - s.x * ka, Y + s.y * ka, C.force, { label: 'F' });
      ctx.beginPath(); ctx.arc(X, Y, 6, 0, 2 * Math.PI); ctx.fillStyle = C.ink; ctx.fill();
      text(ctx, `高さ ${fmt((r - EARTH_R) / 1000)} km`, 10, 18, C.ink2);
    },
  },
  'mech.collision2d': {
    bounds(p, tr) {
      const xs = [...tr.obs.x1, ...tr.obs.x2], ys = [...tr.obs.y1, ...tr.obs.y2];
      const x0 = Math.min(...xs) - C2D_R - 0.1, x1 = Math.max(...xs) + C2D_R + 0.1;
      const y0 = Math.min(...ys) - C2D_R - 0.1, y1 = Math.max(...ys) + C2D_R + 0.1, h = Math.max(y1 - y0, 0.5 * (x1 - x0));
      // 左下（球1は上へ、球2は右下へ進むので空いている）に運動量の図を置く場所
      return { xmin: x0, xmax: x1, ymin: Math.min(y0, -C2D_R) - 0.28 * (x1 - x0), ymax: Math.max(y1, y0 + h * 0.6) };
    },
    draw(ctx, V, s, p, tr, C, model) {
      const tc = model.collisionTime(p), hit = s.t > tc, R = C2D_R * V.s, k = 0.45 / p.v0 * V.s;
      line(ctx, tr.states.map(q => [V.X(q.x1), V.Y(q.y1)]), C.ink3, { width: 1, dash: [3, 4] });
      line(ctx, tr.states.map(q => [V.X(q.x2), V.Y(q.y2)]), C.ink3, { width: 1, dash: [3, 4] });
      line(ctx, upto(tr, s.t, q => V.X(q.x1), q => V.Y(q.y1)), C.accent, { width: 1.6 });
      if (hit) line(ctx, upto(tr, s.t, q => V.X(q.x2), q => V.Y(q.y2)), C.force, { width: 1.6 });
      // 衝突の瞬間：接した位置（うすく）と、中心を結ぶ線・衝突後の向きのなす角
      const cx = model.contactX(p), cy = 2 * C2D_R * p.b;
      if (hit) {
        ctx.save(); ctx.globalAlpha = 0.35;
        for (const [x, y, col] of [[cx, cy, C.accent], [0, 0, C.force]]) { ctx.beginPath(); ctx.arc(V.X(x), V.Y(y), R, 0, 2 * Math.PI); ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.setLineDash([3, 3]); ctx.stroke(); }
        ctx.restore();
        line(ctx, [[V.X(cx - 0.4 * (0 - cx)), V.Y(cy - 0.4 * (0 - cy))], [V.X(0 + 0.4 * (0 - cx)), V.Y(0 + 0.4 * (0 - cy))]], C.ink3, { width: 1, dash: [6, 3] });
        const ms = model.measures(p);
        if (ms.sep != null) {
          const ox = V.X(cx / 2), oy = V.Y(cy / 2), a1 = -ms.th1 * Math.PI / 180, a2 = -ms.th2 * Math.PI / 180, r = 34;
          for (const a of [a1, a2]) line(ctx, [[ox, oy], [ox + Math.cos(a) * r * 1.6, oy + Math.sin(a) * r * 1.6]], C.ink2, { width: 1, dash: [2, 3] });
          let lo = Math.min(a1, a2), hi = Math.max(a1, a2); if (hi - lo > Math.PI) [lo, hi] = [hi, lo + 2 * Math.PI];
          ctx.save(); ctx.beginPath(); ctx.arc(ox, oy, r * 0.7, lo, hi); ctx.strokeStyle = C.comp; ctx.lineWidth = 1.5; ctx.stroke(); ctx.restore();
          const am = (lo + hi) / 2;
          text(ctx, `${fmt(ms.sep)}°`, ox + Math.cos(am) * (r * 0.7 + 16), oy + Math.sin(am) * (r * 0.7 + 12), C.comp, { align: 'center', base: 'middle', font: 'bold 12px -apple-system, sans-serif' });
        }
      }
      for (const [x, y, vx, vy, col, name] of [[s.x1, s.y1, s.v1x, s.v1y, C.accent, '1'], [s.x2, s.y2, s.v2x, s.v2y, C.force, '2']]) {
        ctx.beginPath(); ctx.arc(V.X(x), V.Y(y), R, 0, 2 * Math.PI); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.stroke();
        text(ctx, name, V.X(x), V.Y(y), col, { align: 'center', base: 'middle', font: 'bold 12px -apple-system, sans-serif' });
        if (Math.hypot(vx, vy) > 1e-9) arrow(ctx, V.X(x), V.Y(y), V.X(x) + vx * k, V.Y(y) - vy * k, col, { width: 2, label: name === '1' ? 'v₁' : 'v₂' });
      }
      // 運動量のベクトル（右下）：衝突前 p = m₁v₀、衝突後 m₁v₁' + m₂v₂'（つなぐと同じベクトル）
      const m2 = p.mr * C2D_M1, P0 = [C2D_M1 * p.v0, 0], P1 = [C2D_M1 * s.v1x, C2D_M1 * s.v1y], pts = [[0, 0], P0, P1];
      const bw = Math.min(150, V.W * 0.42), bh = 74, bx = 8, by = V.H - bh - 8;
      const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
      const sx = Math.min((bw - 24) / Math.max(1e-9, Math.max(...xs) - Math.min(...xs)), (bh - 28) / Math.max(1e-9, Math.max(...ys) - Math.min(...ys), 0.3 * P0[0]));
      const ox = bx + 12 - Math.min(...xs) * sx, oy = by + 20 + Math.max(...ys) * sx;
      ctx.save(); ctx.fillStyle = C.paper; ctx.globalAlpha = 0.85; ctx.fillRect(bx, by, bw, bh); ctx.restore();
      ctx.strokeStyle = C.line; ctx.lineWidth = 1; ctx.strokeRect(bx, by, bw, bh);
      text(ctx, hit ? '運動量：m₁v₁\' + m₂v₂\' = p' : '運動量 p = m₁v₀', bx + 6, by + 13, C.ink2, { font: '11px -apple-system, sans-serif' });
      arrow(ctx, ox, oy, ox + P0[0] * sx, oy, C.ink3, { width: hit ? 1.2 : 2.2, dash: hit ? [3, 3] : null, head: 7 });
      if (hit) {
        arrow(ctx, ox, oy, ox + P1[0] * sx, oy - P1[1] * sx, C.accent, { width: 2, head: 7 });
        arrow(ctx, ox + P1[0] * sx, oy - P1[1] * sx, ox + (P1[0] + m2 * s.v2x) * sx, oy - (P1[1] + m2 * s.v2y) * sx, C.force, { width: 2, head: 7 });
      }
      text(ctx, hit ? '衝突後' : '衝突前', 10, 18, C.ink2, { font: 'bold 12px -apple-system, sans-serif' });
      if (hit) text(ctx, `K'/K = ${fmt(model.measures(p).Kratio)}`, 10, 34, C.ink2);
    },
  },
  'mech.coupled': {
    bounds(p, tr) {
      const span = Math.max(...tr.obs.xc) - Math.min(...tr.obs.xc);
      return { xmin: -1.62, xmax: 1.62, ymin: -0.3, ymax: 0.72, follow: span > 0.25 };
    },
    draw(ctx, V, s, p, tr, C, model) {
      const off = V.b.follow ? s.xc : 0, X = (x) => V.X(x - off), bw = 0.3, bh = 0.24, y = bh / 2;
      // 床（目盛りは床に固定。重心を追いかけるときも、床の目盛りで動きが分かる）
      line(ctx, [[0, V.Y(0)], [V.W, V.Y(0)]], C.ink2, { width: 2 });
      for (let g = Math.ceil((off - 1.8) / 0.25) * 0.25; g <= off + 1.8; g += 0.25) line(ctx, [[X(g), V.Y(0)], [X(g) - 6, V.Y(0) + 7]], C.ink3, { width: 1 });
      const c1 = -GAP_C / 2 + s.x1, c2 = GAP_C / 2 + s.x2;   // 物体の中心
      if (p.walls) {
        for (const w of [-1.5, 1.5]) { line(ctx, [[X(w), V.Y(0)], [X(w), V.Y(0.42)]], C.ink2, { width: 3 }); for (let h = 0.04; h < 0.42; h += 0.07) line(ctx, [[X(w), V.Y(h)], [X(w) + Math.sign(w) * 7, V.Y(h + 0.05)]], C.ink3, { width: 1 }); }
        spring(ctx, X(-1.5), X(c1 - bw / 2), V.Y(y), C.ink, 10);
        spring(ctx, X(c2 + bw / 2), X(1.5), V.Y(y), C.ink, 10);
      }
      spring(ctx, X(c1 + bw / 2), X(c2 - bw / 2), V.Y(y), C.comp, 12);
      for (const [c, col, name] of [[c1, C.accent, '1'], [c2, C.force, '2']]) {
        ctx.fillStyle = C.card; ctx.strokeStyle = col; ctx.lineWidth = 2;
        ctx.fillRect(X(c - bw / 2), V.Y(bh), bw * V.s, bh * V.s); ctx.strokeRect(X(c - bw / 2), V.Y(bh), bw * V.s, bh * V.s);
        text(ctx, name, X(c), V.Y(bh / 2), col, { align: 'center', base: 'middle', font: 'bold 13px -apple-system, sans-serif' });
      }
      // つり合いの位置（点線）と重心の印
      for (const e of [-GAP_C / 2, GAP_C / 2]) line(ctx, [[X(e), V.Y(bh + 0.06)], [X(e), V.Y(-0.02)]], C.ink3, { width: 1, dash: [3, 3] });
      const gx = X(s.xc);
      line(ctx, [[gx, V.Y(-0.03)], [gx - 7, V.Y(-0.03) + 11], [gx + 7, V.Y(-0.03) + 11]], C.good, { width: 1.5, close: true, fill: C.good });
      text(ctx, '重心', gx, V.Y(-0.03) + 25, C.good, { align: 'center', font: 'bold 11px -apple-system, sans-serif' });
      // エネルギーの分け前（棒）
      const E = Math.max(s.E, 1e-12), bx = 10, bwid = Math.min(150, V.W * 0.38);
      for (const [i, e, col, name] of [[0, s.E1, C.accent, '物体1'], [1, s.E2, C.force, '物体2']]) {
        const yy = 30 + i * 15;
        text(ctx, name, bx, yy + 9, C.ink2, { font: '11px -apple-system, sans-serif' });
        ctx.fillStyle = C.line; ctx.fillRect(bx + 40, yy, bwid, 10);
        ctx.fillStyle = col; ctx.fillRect(bx + 40, yy, bwid * Math.max(0, Math.min(1, e / E)), 10);
      }
      const ms = model.measures(p);
      text(ctx, `エネルギーの分け前　f₁ = ${fmt(ms.f1)} Hz・f₂ = ${fmt(ms.f2)} Hz`, 10, 18, C.ink2);
      if (V.b.follow) text(ctx, '重心とともに動く視点', V.W - 10, V.H - 8, C.ink3, { align: 'right', font: '11px -apple-system, sans-serif' });
    },
  },
  'mech.rigid': {
    bounds(p) { return p.setup ? { xmin: -0.45, xmax: RIGID_L + 0.45, ymin: -0.75, ymax: 1.0 } : { xmin: -0.75, xmax: 2.55, ymin: -0.35, ymax: 2.75 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const failed = tr.events.length > 0 && s.t >= tr.events[0].t - 1e-9 || !s.ok, m = p.mr * RIGID_M, Wt = (RIGID_M + m) * 9.8;
      const kF = (p.setup ? 0.55 : 0.9) / Wt * V.s, rodCol = failed ? C.force : C.ink2, sFr = s.xw / RIGID_L;
      const lab = { font: '12px -apple-system, sans-serif' };
      const hatch = (x0, y0, x1, y1, dx, dy) => { const n = Math.max(2, Math.round(Math.hypot(x1 - x0, y1 - y0) / 10)); for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n; line(ctx, [[x, y], [x + dx, y + dy]], C.ink3, { width: 1 }); } };
      const weight = (x, y) => { const w = 0.16 * V.s; ctx.fillStyle = C.card; ctx.strokeStyle = C.comp; ctx.lineWidth = 2; ctx.fillRect(x - w / 2, y - w, w, w); ctx.strokeRect(x - w / 2, y - w, w, w); };
      if (!p.setup) {
        const th = p.theta, B = [RIGID_L * Math.cos(th), 0], T = [0, RIGID_L * Math.sin(th)];
        line(ctx, [[V.X(-0.75), V.Y(0)], [V.X(2.55), V.Y(0)]], C.ink2, { width: 2 }); hatch(V.X(-0.75), V.Y(0), V.X(2.55), V.Y(0), -6, 7);
        line(ctx, [[V.X(0), V.Y(0)], [V.X(0), V.Y(2.3)]], C.ink2, { width: 2 }); hatch(V.X(0), V.Y(0), V.X(0), V.Y(2.3), -7, 6);
        if (failed) { const b2 = Math.min(B[0] + 0.25, RIGID_L * 0.995); ctx.save(); ctx.globalAlpha = 0.3; line(ctx, [[V.X(b2), V.Y(0)], [V.X(0), V.Y(Math.sqrt(RIGID_L ** 2 - b2 ** 2))]], C.force, { width: 6 }); ctx.restore(); arrow(ctx, V.X(B[0]) + 10, V.Y(0) + 12, V.X(B[0]) + 40, V.Y(0) + 12, C.force, { width: 1.8 }); }
        line(ctx, [[V.X(B[0]), V.Y(B[1])], [V.X(T[0]), V.Y(T[1])]], rodCol, { width: 7 });
        ctx.save(); ctx.strokeStyle = C.ink3; ctx.beginPath(); ctx.arc(V.X(B[0]), V.Y(0), 26, Math.PI, Math.PI + th); ctx.stroke(); ctx.restore();
        text(ctx, `${fmt(th * 180 / Math.PI)}°`, V.X(B[0]) - 40 * Math.cos(th / 2), V.Y(0) - 40 * Math.sin(th / 2) + 4, C.ink2, { ...lab, align: 'center' });
        const P = [B[0] + (T[0] - B[0]) * sFr, B[1] + (T[1] - B[1]) * sFr], G = [B[0] / 2, T[1] / 2];
        if (m > 0) weight(V.X(P[0]), V.Y(P[1]) - 4);
        // 重力の矢印：ラベルは Mg を右、mg を左に置く（おもりが重心の近くでも重ならないように）
        const lf = 'italic 14px "Times New Roman", serif';
        arrow(ctx, V.X(G[0]), V.Y(G[1]), V.X(G[0]), V.Y(G[1]) + RIGID_M * 9.8 * kF, C.force);
        text(ctx, 'Mg', V.X(G[0]) + 6, V.Y(G[1]) + RIGID_M * 9.8 * kF + 2, C.force, { font: lf });
        if (m > 0) { arrow(ctx, V.X(P[0]) - 3, V.Y(P[1]), V.X(P[0]) - 3, V.Y(P[1]) + m * 9.8 * kF, C.comp); text(ctx, 'mg', V.X(P[0]) - 8, V.Y(P[1]) + m * 9.8 * kF + 2, C.comp, { font: lf, align: 'right' }); }
        arrow(ctx, V.X(B[0]), V.Y(0), V.X(B[0]), V.Y(0) - s.N1 * kF, C.vel, { label: 'N₁' });
        arrow(ctx, V.X(B[0]), V.Y(0), V.X(B[0]) - s.f * kF, V.Y(0), failed ? C.force : C.good, { label: 'f' });
        arrow(ctx, V.X(T[0]), V.Y(T[1]), V.X(T[0]) + s.N2 * kF, V.Y(T[1]), C.vel, { label: 'N₂' });
        // 最大摩擦力 μN₁ の目盛り（f がここを超えるとすべる）
        const fx = V.X(B[0]) - s.fmax * kF;
        line(ctx, [[fx, V.Y(0) - 7], [fx, V.Y(0) + 7]], C.ink, { width: 2 });
        text(ctx, 'μN₁', fx, V.Y(0) + 20, C.ink2, { align: 'center', font: '11px -apple-system, sans-serif' });
        text(ctx, failed ? 'すべり出す！（f が最大摩擦力 μN₁ を超えた）' : `つり合っている：f = ${fmt(s.f)} N ≦ μN₁ = ${fmt(s.fmax)} N`, 10, 18, failed ? C.force : C.good, { font: 'bold 12px -apple-system, sans-serif' });
      } else {
        const L = RIGID_L, d = p.d * L, yb = 0, hb = 0.07, ground = -0.55, tilt = failed ? -0.12 : 0;
        line(ctx, [[V.X(-0.45), V.Y(ground)], [V.X(L + 0.45), V.Y(ground)]], C.ink2, { width: 2 }); hatch(V.X(-0.45), V.Y(ground), V.X(L + 0.45), V.Y(ground), -6, 7);
        for (const [x, name] of [[0, 'A'], [d, 'B']]) {
          line(ctx, [[V.X(x), V.Y(yb)], [V.X(x - 0.13), V.Y(ground)], [V.X(x + 0.13), V.Y(ground)]], C.ink2, { width: 1.5, close: true, fill: C.line });
          text(ctx, name, V.X(x), V.Y(ground) + 15, C.ink2, { align: 'center', font: 'bold 12px -apple-system, sans-serif' });
        }
        // 板（倒れるときは B を軸に少し回った姿をうすく）
        const plank = (a, col, alpha) => {
          ctx.save(); ctx.globalAlpha = alpha; ctx.translate(V.X(d), V.Y(yb)); ctx.rotate(-a);
          ctx.fillStyle = C.card; ctx.strokeStyle = col; ctx.lineWidth = 2;
          ctx.fillRect(-d * V.s, -hb * V.s, L * V.s, hb * V.s); ctx.strokeRect(-d * V.s, -hb * V.s, L * V.s, hb * V.s); ctx.restore();
        };
        if (failed) plank(tilt, C.force, 0.35);
        plank(0, rodCol, 1);
        const P = sFr * L;
        if (m > 0) weight(V.X(P), V.Y(hb) - 1);
        arrow(ctx, V.X(L / 2), V.Y(hb / 2), V.X(L / 2), V.Y(hb / 2) + RIGID_M * 9.8 * kF, C.force, { label: 'Mg' });
        if (m > 0) arrow(ctx, V.X(P), V.Y(hb) - 0.08 * V.s, V.X(P), V.Y(hb) - 0.08 * V.s + m * 9.8 * kF, C.comp, { label: 'mg' });
        if (Math.abs(s.N1) > 1e-9) arrow(ctx, V.X(0), V.Y(yb), V.X(0), V.Y(yb) - s.N1 * kF, s.N1 < 0 ? C.force : C.vel, { label: 'N₁' });
        arrow(ctx, V.X(d), V.Y(yb), V.X(d), V.Y(yb) - s.N2 * kF, C.vel, { label: 'N₂' });
        text(ctx, failed ? '倒れる！（N₁ < 0 が必要 → B を軸に回る）' : `つり合っている：N₁ = ${fmt(s.N1)} N ≧ 0`, 10, 18, failed ? C.force : C.good, { font: 'bold 12px -apple-system, sans-serif' });
      }
      text(ctx, `モーメント：倒そうとする ${fmt(s.tauTip)} ／ 支えの限界 ${fmt(s.tauHold)} N·m`, 10, 34, C.ink3, { font: '11px -apple-system, sans-serif' });
    },
  },
  'mech.drag': {
    bounds() { return { xmin: 0, xmax: 1, ymin: 0, ymax: 1 }; },
    draw(ctx, V, s, p, tr, C, model) {
      const W = V.W, H = V.H, top = 64, bot = H - 16, ylo = Math.min(0, ...tr.obs.y), yhi = Math.max(...tr.obs.y, 1e-9);
      const Y = (y) => top + (bot - top) * (y - ylo) / (yhi - ylo || 1), cx = Math.min(70, W * 0.18);
      // 左：落ちていく様子（縦の目盛り）
      line(ctx, [[cx - 22, top], [cx - 22, bot]], C.line, { width: 1 });
      for (const v of ticks(ylo, yhi, 4)) { line(ctx, [[cx - 26, Y(v)], [cx - 18, Y(v)]], C.ink3, { width: 1 }); text(ctx, `${fmt(v)}`, cx - 30, Y(v) + 4, C.ink3, { align: 'right', font: '10px -apple-system, sans-serif' }); }
      text(ctx, 'y [m]', cx - 30, top - 8, C.ink3, { align: 'right', font: '10px -apple-system, sans-serif' });
      line(ctx, upto(tr, s.t, () => cx, q => Y(q.y)), C.accent, { width: 1, dash: [2, 3] });
      // 抵抗が無いときの球（比べる）
      const yf = p.v0 * s.t + 0.5 * 9.8 * s.t * s.t;
      if (Y(yf) <= bot) { ctx.beginPath(); ctx.arc(cx + 22, Y(yf), 7, 0, 2 * Math.PI); ctx.strokeStyle = C.ink3; ctx.setLineDash([3, 2]); ctx.stroke(); ctx.setLineDash([]); }
      else text(ctx, '↓ 抵抗なしの球', cx + 16, bot - 16, C.ink3, { font: '10px -apple-system, sans-serif' });
      ctx.beginPath(); ctx.arc(cx, Y(s.y), 8, 0, 2 * Math.PI); ctx.fillStyle = C.accent; ctx.fill();
      // 中央：はたらく力（mg は一定、抵抗 kv は速さとともに大きくなる）
      const bx = cx + 40 + (W - cx - 40) * 0.38, by = top + (bot - top) * 0.42, mg = p.m * 9.8, Lmg = Math.min((bot - by - 20) * 0.8, by - 30 - top, 90);
      ctx.beginPath(); ctx.arc(bx, by, 14, 0, 2 * Math.PI); ctx.fillStyle = C.accent; ctx.fill();
      arrow(ctx, bx, by + 14, bx, by + 14 + Lmg, C.force, { label: 'mg', width: 2.6 });
      const cap = by - 30 - top, Rl = Math.max(-1, Math.min(1, s.R / mg * Lmg / cap)) * cap;
      if (Math.abs(Rl) > 1) arrow(ctx, bx, by - Math.sign(Rl) * 14, bx, by - Math.sign(Rl) * 14 - Rl, C.comp, { label: 'kv', width: 2.6 });
      // 右：速さのメーター（終端速度の目盛り）
      const mx = W - 34, vmax = Math.max(model.vt(p) * 1.25, Math.abs(p.v0) * 1.05, ...tr.obs.v.map(Math.abs)), mh = bot - top;
      const MY = (v) => bot - mh * (v / vmax);
      ctx.strokeStyle = C.line; ctx.lineWidth = 1; ctx.strokeRect(mx - 8, top, 16, mh);
      ctx.fillStyle = C.vel; ctx.globalAlpha = 0.75; const v0y = MY(Math.max(0, s.v)); ctx.fillRect(mx - 8, v0y, 16, bot - v0y); ctx.globalAlpha = 1;
      line(ctx, [[mx - 14, MY(model.vt(p))], [mx + 14, MY(model.vt(p))]], C.force, { width: 2, dash: [4, 3] });
      text(ctx, 'v_t', mx - 16, MY(model.vt(p)) + 4, C.force, { align: 'right', font: 'italic 12px "Times New Roman", serif' });
      text(ctx, '速さ', mx, bot + 13, C.ink3, { align: 'center', font: '10px -apple-system, sans-serif' });
      text(ctx, `v = ${fmt(s.v)} m/s（終端速度 ${fmt(model.vt(p))} m/s の ${fmt(100 * s.v / model.vt(p))}%）`, 10, 18, C.ink2);
      text(ctx, `合力 mg − kv = ${fmt(mg - s.R)} N　時定数 τ = m/k = ${fmt(model.tau(p))} s`, 10, 34, C.ink3, { font: '11px -apple-system, sans-serif' });
    },
  },
};

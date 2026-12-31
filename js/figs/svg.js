// 物理図の SVG を組み立てる部品（v0.7.2・Phase 2-3）。DOM を使わない（node の検査でも同じ図を作る）
//   座標：世界座標（物理の単位。y は上向き）→ SVG 座標。frame(bounds, W, H) で縮尺を決める
//   物理的な意味のある要素には data-phys（名前）・data-kind（力の種類など）を付ける。検査（check.js）はこの属性で図を読み直す
//   色は class（css/style.css の .fg-*）で付け、ライト・ダークのどちらでも読めるようにする
export const FILE_VERSION = '0.7.2';

export const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const r2 = (v) => Math.round(v * 100) / 100;

// 表示する幅（px）が図の既定の幅より狭いとき（スマートフォン）は、viewBox を狭くして文字が小さくなりすぎないようにする。
// 図の描画は同期なので、renderSceneFigure が描く直前に設定し、描いた後に戻す
let viewWidth = null;
export function setViewWidth(w) { viewWidth = w; }

export function frame(b, W = 480, H = 300, pad = 28) {
  if (viewWidth && viewWidth < W) { const k = Math.max(0.6, viewWidth / W); W = Math.round(W * k); H = Math.round(H * Math.sqrt(k)); pad = Math.round(pad * k + 6 * (1 - k)); }
  const sx = (W - 2 * pad) / (b.xmax - b.xmin), sy = (H - 2 * pad) / (b.ymax - b.ymin);
  const s = b.stretch ? null : Math.min(sx, sy);
  const kx = s ?? sx, ky = s ?? sy;
  const ox = pad + ((W - 2 * pad) - kx * (b.xmax - b.xmin)) / 2, oy = pad + ((H - 2 * pad) - ky * (b.ymax - b.ymin)) / 2;
  return { W, H, kx, ky, X: (x) => ox + (x - b.xmin) * kx, Y: (y) => H - oy - (y - b.ymin) * ky };
}

export class Fig {
  constructor(f, { label = '' } = {}) { this.f = f; this.parts = []; this.label = label; }
  attrs(o = {}) {
    return Object.entries(o).filter(([, v]) => v != null && v !== false).map(([k, v]) => ` ${k}="${esc(v)}"`).join('');
  }
  // 世界座標の線（pts = [[x, y], ...]）
  path(pts, cls, extra = {}, close = false) {
    const d = pts.map(([x, y], i) => `${i ? 'L' : 'M'}${r2(this.f.X(x))} ${r2(this.f.Y(y))}`).join(' ') + (close ? ' Z' : '');
    this.parts.push(`<path class="${cls}" d="${d}"${this.attrs(extra)}/>`);
  }
  line(a, b, cls, extra = {}) {
    this.parts.push(`<line class="${cls}" x1="${r2(this.f.X(a[0]))}" y1="${r2(this.f.Y(a[1]))}" x2="${r2(this.f.X(b[0]))}" y2="${r2(this.f.Y(b[1]))}"${this.attrs(extra)}/>`);
  }
  // 矢印：始点 from（作用点）から、世界座標のベクトル vec。phys・kind・value を data 属性に
  arrow(from, vec, cls, { phys, kind = null, value = null, label = null } = {}) {
    const x1 = this.f.X(from[0]), y1 = this.f.Y(from[1]), x2 = this.f.X(from[0] + vec[0]), y2 = this.f.Y(from[1] + vec[1]);
    const L = Math.hypot(x2 - x1, y2 - y1);
    const extra = { 'data-phys': phys, 'data-kind': kind, 'data-value': value };
    if (L < 1e-6) { this.parts.push(`<circle class="${cls} fg-zero" cx="${r2(x1)}" cy="${r2(y1)}" r="2.5"${this.attrs(extra)} data-x1="${r2(x1)}" data-y1="${r2(y1)}" data-x2="${r2(x1)}" data-y2="${r2(y1)}"/>`); return; }
    const ux = (x2 - x1) / L, uy = (y2 - y1) / L, h = Math.min(9, L * 0.45);
    const hx = x2 - ux * h, hy = y2 - uy * h;
    this.parts.push(`<g class="${cls}"${this.attrs(extra)} data-x1="${r2(x1)}" data-y1="${r2(y1)}" data-x2="${r2(x2)}" data-y2="${r2(y2)}">`
      + `<line x1="${r2(x1)}" y1="${r2(y1)}" x2="${r2(hx)}" y2="${r2(hy)}"/>`
      + `<polygon points="${r2(x2)},${r2(y2)} ${r2(hx - uy * h * 0.45)},${r2(hy + ux * h * 0.45)} ${r2(hx + uy * h * 0.45)},${r2(hy - ux * h * 0.45)}"/></g>`);
    // 名前は矢印の先の、さらに先（向きの延長上）に置く：矢印や他の名前と重なりにくい
    if (label) this.parts.push(`<text class="fg-label fg-sym" x="${r2(x2 + ux * 13)}" y="${r2(y2 + uy * 13 + 5)}" text-anchor="middle">${esc(label)}</text>`);
  }
  circle(c, rPx, cls, extra = {}) { this.parts.push(`<circle class="${cls}" cx="${r2(this.f.X(c[0]))}" cy="${r2(this.f.Y(c[1]))}" r="${rPx}"${this.attrs(extra)}/>`); }
  text(p, s, cls = 'fg-label', { dx = 0, dy = 0, anchor = 'start' } = {}) {
    this.parts.push(`<text class="${cls}" x="${r2(this.f.X(p[0]) + dx)}" y="${r2(this.f.Y(p[1]) + dy)}" text-anchor="${anchor}">${esc(s)}</text>`);
  }
  raw(s) { this.parts.push(s); }
  svg() {
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${this.f.W} ${this.f.H}" class="fg" role="img" aria-label="${esc(this.label)}">${this.parts.join('')}</svg>`;
  }
}

// 描いた SVG から、物理的な意味のある矢印を読み直す（検査用。SVG 座標なので y は下向き）
export function drawnArrows(svg) {
  const out = [];
  const re = /<(?:g|circle) class="([^"]*)"([^>]*?)data-x1="([-\d.]+)" data-y1="([-\d.]+)" data-x2="([-\d.]+)" data-y2="([-\d.]+)"/g;
  let m;
  while ((m = re.exec(svg))) {
    const a = m[2], g = (n) => { const r = a.match(new RegExp(`${n}="([^"]*)"`)); return r ? r[1] : null; };
    out.push({ cls: m[1], phys: g('data-phys'), kind: g('data-kind'), value: g('data-value') != null ? +g('data-value') : null,
      x1: +m[3], y1: +m[4], x2: +m[5], y2: +m[6] });
  }
  return out;
}

// 数値の表示（有効数字3桁）
export function num(v, d = 3) {
  if (!Number.isFinite(v)) return '—';
  const a = Math.abs(v);
  if (a !== 0 && (a >= 1e4 || a < 1e-2)) { const e = Math.floor(Math.log10(a)); return `${(v / 10 ** e).toFixed(2)}×10^${e}`; }
  return (+v.toPrecision(d)).toString();
}

// グラフを SVG の文字列にする（v0.7.2・Phase 2-2）。数値は plotData（data.js）が場面から作ったものだけを使う。
//   色は class（css/style.css の .svp-*）で付けるので、ライト・ダークのどちらでも読める。DOM を使わない（node のテストで形を確かめる）。
//   注記の要素には data-ann・data-value を付ける（テストと代替テキスト用）
import { annotationText, unitText, valueAt } from './analysis.js';
import { ticks } from './ticks.js';
export const FILE_VERSION = '0.7.2';

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
export function fmt(v) {
  if (v == null || !Number.isFinite(v)) return '—';
  const a = Math.abs(v);
  if (a !== 0 && (a >= 1e5 || a < 1e-3)) { const e = Math.floor(Math.log10(a)); return `${(v / 10 ** e).toFixed(2)}×10${String(e).split('').map(c => SUP[c]).join('')}`; }
  if (a < 1e-9) return '0';
  return (+v.toPrecision(3)).toString();
}
const axisText = (a) => `${a.label}${unitText(a.unit) ? ` [${unitText(a.unit)}]` : ''}`;

let clipSeq = 0;
export function plotSVG(data, { width = 560, height = 260 } = {}) {
  // 近似を使えない条件（advanced の量で quantitative が ok でない）：グラフも数値も描かず、理由だけ（v0.7.3）
  if (data.blocked) return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} 60" class="svp svp-blocked" role="img" aria-label="${esc(altText(data))}" data-blocked="1"><rect class="svp-frame" x="1" y="1" width="${width - 2}" height="58"/><text class="svp-note" x="12" y="34">${esc(`${axisText(data.axes.y[0])}：この条件ではグラフを描きません（理由は図の下）`)}</text></svg>`;
  // 注記の文はグラフの下に1行ずつ（曲線と重ならないように）
  const nNotes = data.annotations.filter(a => annotationText(a, fmt)).length;
  // 凡例：幅に収まらなければ折り返し、その分だけグラフを下げる（スマートフォンで項目が切れないように）
  const legend = [];
  if (data.series.length > 1 || data.fn) {
    const items = data.series.map((s, i) => ({ cls: s.compare ? `svp-s${s.compare % 4} svp-dash` : `svp-s${data.series.length > 1 && !s.compare ? i % 4 : 0}`, label: s.label }));
    if (data.fn) items.push({ cls: 'svp-fn', label: '式' });
    const x0 = 58, x1 = width - 14; let x = x0, row = 0;
    for (const it of items) {
      const w = 30 + [...it.label].reduce((a, c) => a + (c.charCodeAt(0) > 255 ? 12 : 6.5), 0);
      if (x + w > x1 && x > x0) { row++; x = x0; }
      legend.push({ ...it, x, row }); x += w;
    }
  }
  const rows = legend.length ? legend[legend.length - 1].row + 1 : 0;
  // 凡例（上）→ 縦軸の量と単位 → グラフの枠 の順に並べる
  // 狭い幅（スマートフォン）では、横軸の量の名前と注記の1行目が重ならないよう、注記を1行下げる（v0.7.3）
  const gap = nNotes && width < 480 ? 16 : 0;
  const P = { l: 58, r: 14, t: 30 + rows * 16, b: 34 + nNotes * 16 + gap };
  height += nNotes * 16 + rows * 16 + gap;
  const all = [...data.series, ...(data.fn ? [{ xs: data.fn.xs, ys: data.fn.ys }] : [])];
  let x0 = Math.min(...all.map(s => Math.min(...s.xs))), x1 = Math.max(...all.map(s => Math.max(...s.xs)));
  let y0 = Math.min(0, ...all.map(s => Math.min(...s.ys))), y1 = Math.max(0, ...all.map(s => Math.max(...s.ys)));
  if (data.view && data.view.x) [x0, x1] = data.view.x;
  if (data.view && data.view.y) [y0, y1] = data.view.y;
  else { const pad = (y1 - y0) * 0.08 || 1; y0 -= y0 < 0 ? pad : 0; y1 += pad; }
  if (!(x1 > x0)) { x0 -= 1; x1 += 1; }
  if (!(y1 > y0)) { y0 -= 1; y1 += 1; }
  const W = width, H = height;
  const X = (x) => P.l + (W - P.l - P.r) * (x - x0) / (x1 - x0), Y = (y) => P.t + (H - P.t - P.b) * (y1 - y) / (y1 - y0);
  const r2 = (v) => Math.round(v * 100) / 100;
  const out = [];
  out.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" class="svp" role="img" aria-label="${esc(altText(data))}">`);
  // clipPath の id は図ごとに変える（同じページに複数のグラフがあると、同じ id の最初の枠で切られてしまう。v0.7.3 で修正）
  const clipId = `svpclip${++clipSeq}`;
  out.push(`<defs><clipPath id="${clipId}"><rect x="${P.l}" y="${P.t}" width="${W - P.l - P.r}" height="${H - P.t - P.b}"/></clipPath></defs>`);
  // 目盛り
  for (const v of ticks(y0, y1, 4)) out.push(`<line class="svp-grid" x1="${P.l}" x2="${W - P.r}" y1="${r2(Y(v))}" y2="${r2(Y(v))}"/><text class="svp-tick" x="${P.l - 5}" y="${r2(Y(v)) + 3.5}" text-anchor="end">${esc(fmt(v))}</text>`);
  for (const v of ticks(x0, x1, 5)) out.push(`<line class="svp-grid" y1="${P.t}" y2="${H - P.b}" x1="${r2(X(v))}" x2="${r2(X(v))}"/><text class="svp-tick" y="${H - P.b + 13}" x="${r2(X(v))}" text-anchor="middle">${esc(fmt(v))}</text>`);
  if (y0 < 0 && y1 > 0) out.push(`<line class="svp-axis" x1="${P.l}" x2="${W - P.r}" y1="${r2(Y(0))}" y2="${r2(Y(0))}"/>`);
  out.push(`<rect class="svp-frame" x="${P.l}" y="${P.t}" width="${W - P.l - P.r}" height="${H - P.t - P.b}"/>`);
  // 軸の量と単位（必須）
  out.push(`<text class="svp-label" x="${W - P.r}" y="${H - P.b + 28}" text-anchor="end" data-axis="x">${esc(axisText(data.axes.x))}</text>`);
  out.push(`<text class="svp-label" x="${P.l}" y="${P.t - 8}" data-axis="y">${esc(data.axes.y.length === 1 ? axisText(data.axes.y[0]) : (unitText(data.axes.y[0].unit) ? `[${unitText(data.axes.y[0].unit)}]` : ''))}</text>`);
  out.push(`<g clip-path="url(#${clipId})">`);
  // 面積の注記は線の下に
  for (const a of data.annotations.filter(a => a.kind === 'area')) {
    const s = data.series[0], pts = [];
    const range = a.at && a.at.length === 2 ? [Math.min(...a.at), Math.max(...a.at)] : null;
    if (range) {
      pts.push([range[0], 0], [range[0], valueAt(s.xs, s.ys, range[0])]);
      s.xs.forEach((x, i) => { if (x > range[0] && x < range[1]) pts.push([x, s.ys[i]]); });
      pts.push([range[1], valueAt(s.xs, s.ys, range[1])], [range[1], 0]);
    } else { s.xs.forEach((x, i) => pts.push([x, s.ys[i]])); pts.push([s.xs[s.xs.length - 1], 0], [s.xs[0], 0]); }
    out.push(`<polygon class="svp-area" data-ann="area" data-value="${a.value}" points="${pts.map(([x, y]) => `${r2(X(x))},${r2(Y(y))}`).join(' ')}"/>`);
  }
  data.series.forEach((s, i) => {
    const cls = s.compare ? `svp-line svp-s${s.compare % 4} svp-dash` : `svp-line svp-s${data.series.length > 1 && !s.compare ? i % 4 : 0}`;
    out.push(`<polyline class="${cls}" data-series="${esc(s.key)}" points="${s.xs.map((x, k) => `${r2(X(x))},${r2(Y(s.ys[k]))}`).join(' ')}"/>`);
  });
  if (data.fn) out.push(`<polyline class="svp-line svp-fn" data-series="fn" points="${data.fn.xs.map((x, k) => `${r2(X(x))},${r2(Y(data.fn.ys[k]))}`).join(' ')}"/>`);
  for (const a of data.annotations) {
    if (a.kind === 'slope' && a.point) {
      const dx = (x1 - x0) * 0.12, xa = a.point.x - dx, xb = a.point.x + dx;
      out.push(`<line class="svp-tan" data-ann="slope" data-value="${a.value}" x1="${r2(X(xa))}" y1="${r2(Y(a.point.y - a.value * dx))}" x2="${r2(X(xb))}" y2="${r2(Y(a.point.y + a.value * dx))}"/>`);
      out.push(`<circle class="svp-pt" cx="${r2(X(a.point.x))}" cy="${r2(Y(a.point.y))}" r="3.5"/>`);
    } else if (a.kind === 'point' && a.point) {
      out.push(`<circle class="svp-pt" data-ann="point" data-value="${a.value}" cx="${r2(X(a.point.x))}" cy="${r2(Y(a.point.y))}" r="4"/>`);
    } else if (a.kind === 'mark') {
      if (a.axis === 'y') out.push(`<line class="svp-mark" data-ann="mark" data-axis="y" data-measure="${esc(a.measure.key)}" data-value="${a.value}" x1="${P.l}" x2="${W - P.r}" y1="${r2(Y(a.value))}" y2="${r2(Y(a.value))}"/>`);
      else out.push(`<line class="svp-mark" data-ann="mark" data-measure="${esc(a.measure.key)}" data-value="${a.value}" x1="${r2(X(a.value))}" x2="${r2(X(a.value))}" y1="${P.t}" y2="${H - P.b}"/>`);
    } else if (a.kind === 'asymptote') {
      out.push(`<line class="svp-asym" data-ann="asymptote" data-value="${a.value}" x1="${P.l}" x2="${W - P.r}" y1="${r2(Y(a.value))}" y2="${r2(Y(a.value))}"/>`);
    }
  }
  out.push('</g>');
  // 注記の文（グラフの右上から順に）と凡例
  const notes = [];
  let k = 0;
  data.annotations.forEach((a, i) => { const t = annotationText(a, fmt); if (t) notes.push(`<text class="svp-note" x="${P.l}" y="${H - P.b + 34 + gap + (k++) * 16}" data-note="${i}">${esc(`${'①②③④⑤⑥'[i] || ''} ${t}`)}</text>`); });
  // 注記の番号を図の上にも（どの印の説明か）
  data.annotations.forEach((a, i) => { if (a.kind === 'mark' && a.axis === 'y' && a.value >= y0 && a.value <= y1) notes.push(`<text class="svp-note" x="${W - P.r - 14}" y="${r2(Y(a.value)) - 4}">${'①②③④⑤⑥'[i] || ''}</text>`); });
  data.annotations.forEach((a, i) => { if (a.kind === 'mark' && a.axis !== 'y' && a.value >= x0 && a.value <= x1) notes.push(`<text class="svp-note" x="${r2(X(a.value)) + 3}" y="${P.t + 12 + (i % 3) * 13}">${'①②③④⑤⑥'[i] || ''}</text>`); });
  data.annotations.forEach((a, i) => { const pt = a.point || (a.kind === 'area' && data.series[0] ? null : null); if (pt) notes.push(`<text class="svp-note" x="${r2(X(pt.x)) + 6}" y="${r2(Y(pt.y)) - 6}">${'①②③④⑤⑥'[i] || ''}</text>`); });
  out.push(...notes);
  for (const it of legend) { const y = 10 + it.row * 16; out.push(`<line class="svp-line ${it.cls}" x1="${it.x}" x2="${it.x + 18}" y1="${y}" y2="${y}"/><text class="svp-legend" x="${it.x + 22}" y="${y + 4}">${esc(it.label)}</text>`); }
  out.push('</svg>');
  return out.join('');
}

// 代替テキスト：軸・系列・注記の値（読み上げ・画像を見られない人向け）
export function altText(data) {
  if (data.blocked) return `${data.blocked}${data.notice ? `（${data.notice}）` : ''}`;
  const ax = `${axisText(data.axes.y[0])} と ${axisText(data.axes.x)} のグラフ`;
  const cmp = data.series.filter(s => s.compare).map(s => s.label);
  const notes = data.annotations.map(a => annotationText(a, fmt)).filter(Boolean);
  return [data.notice ? data.notice.replace(/。$/, '') : '', ax, cmp.length ? `比較：${cmp.join('、')}` : '', notes.join('。')].filter(Boolean).join('。');
}

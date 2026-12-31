// 図の型 rays：薄いレンズの作図（v0.7.2・Phase 2-3）
//   場面 optics.lens（p = { f, a, h }）。物体（x = −a、高さ h）・レンズ（x = 0）・焦点（±f）・3本の代表的な光線・像（x = b、高さ h'）
//   光線（実線）と、虚像を作る光線の延長（点線）を区別する。実像は実線の矢印、虚像は点線の矢印
//   検査：レンズの式 1/a + 1/b = 1/f、各光線（実像なら進む光線、虚像なら逆向きの延長）が像の先端を通る、
//         実像 ⇔ b > 0 ⇔ 像が実線、倒立 ⇔ h' < 0、倍率 |h'/h| = |b|/a、虚像なら延長の点線がある
import { Fig, frame, num } from './svg.js';
import { close, distToLine } from './check.js';
export const FILE_VERSION = '0.7.2';

export default {
  type: 'rays',
  sims: ['optics.lens'],
  render(scene) {
    const { f: F, a, h } = scene.p, st = scene.state(), b = st.b, h2 = st.h2;
    const fin = Number.isFinite(b) && b != null;
    const xs = [-a, -Math.abs(F), Math.abs(F), ...(fin ? [b] : [])];
    const xmin = Math.min(...xs) - 0.4, xmax = Math.max(...xs, Math.abs(F) * 2) + 0.4;
    const ymax = Math.max(h, fin ? Math.abs(h2) : 0) * 1.35 + 0.1;
    const fr = frame({ xmin, xmax, ymin: -ymax, ymax }, 520, 280);
    const G = new Fig(fr, { label: `${F > 0 ? '凸' : '凹'}レンズ（焦点距離 ${num(Math.abs(F))} m）、物体までの距離 ${num(a)} m：` + (fin ? `${b > 0 ? '実像' : '虚像'}がレンズから ${num(Math.abs(b))} m の${b > 0 ? '反対側' : '物体と同じ側'}に、${h2 < 0 ? '倒立' : '正立'}・倍率 ${num(Math.abs(h2 / h))}` : '像はできない（光は平行になる）') });
    G.line([xmin, 0], [xmax, 0], 'fg-axis', { 'data-phys': 'axis' });
    G.line([0, -ymax * 0.9], [0, ymax * 0.9], F > 0 ? 'fg-lens fg-convex' : 'fg-lens fg-concave', { 'data-phys': 'lens', 'data-f': F });
    for (const s of [-1, 1]) { G.circle([s * Math.abs(F), 0], 3, 'fg-focus', { 'data-phys': s < 0 ? 'F1' : 'F2' }); G.text([s * Math.abs(F), 0], 'F', 'fg-label fg-sym', { anchor: 'middle', dy: 15 }); }
    G.line([-a, 0], [-a, h], 'fg-object', { 'data-phys': 'object' });
    G.text([-a, h], '物体', 'fg-label fg-small', { anchor: 'middle', dy: -6 });
    const tip = [-a, h], rays = [];
    // 3本の代表的な光線（レンズを出た後は、点 (0, y0) から傾き k の直線）
    const rr = [
      { name: 'parallel', hit: [0, h], y0: h, k: -h / F },   // 光軸に平行に入る → 焦点を通る（凹レンズは手前の焦点から出たように広がる）
      { name: 'center', hit: [0, 0], y0: 0, k: -h / a },     // レンズの中心を通る → そのまま直進
    ];
    // 焦点（凸：手前の焦点 x = −f、凹：向こう側の焦点 x = −f）に向かう光線 → 光軸に平行に出る。物体が焦点にあるときは描かない
    if (Math.abs(a - F) > 1e-9) { const y0 = h * F / (F - a); rr.push({ name: 'focal', hit: [0, y0], y0, k: 0 }); }
    for (const r of rr) {
      G.line(tip, r.hit, 'fg-ray', { 'data-phys': `ray-${r.name}-in` });
      const x2 = xmax, y2 = r.y0 + r.k * x2;
      G.line(r.hit, [x2, y2], 'fg-ray', { 'data-phys': `ray-${r.name}-out` });
      rays.push({ name: r.name, in: [tip, r.hit], out: [r.hit, [x2, y2]] });
      if (fin && b < 0) {   // 虚像：出た光線を逆向きに延長（点線）
        const x3 = b - 0.2, y3 = r.y0 + r.k * x3;
        G.line(r.hit, [x3, y3], 'fg-ray-ext', { 'data-phys': `ray-${r.name}-ext` });
        rays[rays.length - 1].ext = [r.hit, [x3, y3]];
      }
    }
    if (fin) {
      G.line([b, 0], [b, h2], b > 0 ? 'fg-image fg-real' : 'fg-image fg-virtual', { 'data-phys': 'image', 'data-real': b > 0 ? 1 : 0 });
      G.text([b, h2], b > 0 ? '実像' : '虚像', 'fg-label fg-small', { anchor: 'middle', dy: h2 < 0 ? 14 : -6 });
    }
    return { f: fr, svg: G.svg(), facts: { arrows: [], rays, F, a, h, b, h2, fin } };
  },
  check(scene, o) {
    const errs = [], { rays, F, a, h, b, h2, fin } = o.facts;
    if (!fin) {
      for (const r of rays) { const [p0, p1] = r.out; if (Math.abs((p1[1] - p0[1]) / (p1[0] - p0[0]) - (rays[0].out[1][1] - rays[0].out[0][1]) / (rays[0].out[1][0] - rays[0].out[0][0])) > 1e-9) errs.push('物体が焦点にあるのに、出た光線が平行ではありません'); }
      if (/data-phys="image"/.test(o.svg)) errs.push('像ができないのに像が描かれています');
      return errs;
    }
    if (!close(1 / a + 1 / b, 1 / F, 1e-9 * Math.abs(1 / F))) errs.push(`レンズの式 1/a + 1/b = 1/f が成り立ちません（a = ${a}, b = ${b}, f = ${F}）`);
    if (!close(Math.abs(h2 / h), Math.abs(b) / a, 1e-9)) errs.push('倍率が |b|/a ではありません');
    const tol = 1e-6 * (Math.abs(b) + a + Math.abs(F));
    for (const r of rays) {
      const seg = b > 0 ? r.out : r.ext;
      if (!seg) { errs.push(`虚像なのに光線 ${r.name} の延長（点線）がありません`); continue; }
      if (distToLine([b, h2], seg[0], seg[1]) > tol) errs.push(`光線 ${r.name}${b > 0 ? '' : ' の延長'} が像の先端を通りません`);
    }
    const real = /data-phys="image" data-real="1"/.test(o.svg), solid = /class="fg-image fg-real"[^>]*data-phys="image"/.test(o.svg);
    if ((b > 0) !== real || real !== solid) errs.push('実像・虚像の区別（b の符号・実線と点線）が合いません');
    if (b < 0 && !/fg-ray-ext/.test(o.svg)) errs.push('虚像なのに光線の延長が点線で描かれていません');
    if ((h2 < 0) !== (b > 0 && F > 0)) errs.push('倒立・正立が像の種類と合いません（薄いレンズの実像は倒立、虚像は正立）');
    return errs;
  },
};

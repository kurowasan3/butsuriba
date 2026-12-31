// 図の型 spring：ばね振り子（水平）の、時刻 t の変位・速度・加速度・ばねの力（v0.7.2・Phase 2-3）
//   場面 mech.spring（p = { m, k, A }）の状態 x, v, a から描く。矢印の長さは種類ごとの縮尺 × 値
//   検査：a = −(k/m)x、F = ma（ばねの力と加速度は同じ向き）、各矢印の向き＝値の符号、長さ∝値、ばねの力の作用点はおもりのばね側の面
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, checkArrow1D, rel } from './check.js';
export const FILE_VERSION = '0.7.2';

export default {
  type: 'spring',
  sims: ['mech.spring'],
  render(scene, { show = ['x', 'v', 'a', 'F'] } = {}) {
    const { m, k, A } = scene.p, st = scene.state(), w = Math.sqrt(k / m);
    const Am = Math.max(A, 1e-6), bw = Am * 0.45, bh = Am * 0.35, wall = -Am * 2.2;
    const f = frame({ xmin: wall - Am * 0.15, xmax: Am * 1.9, ymin: -Am * 0.9, ymax: Am * 1.05 }, 480, 220);
    const g = new Fig(f, { label: `ばね振り子：時刻 ${num(st.t)} s の変位 ${num(st.x)} m・速度 ${num(st.v)} m/s・加速度 ${num(st.a)} m/s²` });
    const L = Am * 0.6;   // 値が最大のときの矢印の長さ
    const sc = { v: L / (Am * w || 1), a: L / (Am * w * w || 1), F: L / (k * Am || 1) };
    // 床・壁・つり合いの位置
    g.line([wall, -bh / 2], [Am * 1.8, -bh / 2], 'fg-ground');
    g.line([wall, -bh / 2], [wall, bh * 1.6], 'fg-ground');
    g.line([0, -bh * 1.6], [0, bh * 2.1], 'fg-ref', { 'data-phys': 'equilibrium' });
    g.text([0, bh * 2.1], 'つり合いの位置', 'fg-label fg-small', { anchor: 'middle', dy: -4 });
    // ばね（ジグザグ）
    const x0 = wall, x1 = st.x - bw / 2, n = 12, pts = [[x0, 0]];
    for (let i = 1; i < n; i++) pts.push([x0 + (x1 - x0) * i / n, (i % 2 ? 1 : -1) * bh * 0.25]);
    pts.push([x1, 0]);
    g.path(pts, 'fg-spring', { 'data-phys': 'spring' });
    g.path([[st.x - bw / 2, -bh / 2], [st.x + bw / 2, -bh / 2], [st.x + bw / 2, bh / 2], [st.x - bw / 2, bh / 2]], 'fg-body', { 'data-phys': 'mass' }, true);
    g.text([st.x, 0], 'm', 'fg-label fg-sym', { anchor: 'middle', dy: 4 });
    const arrows = [];
    const add = (phys, kind, from, value, scale, label, yoff = 0) => {
      const a = { phys, kind, from: [from[0], from[1] + yoff], vec: [value * scale, 0], value, scale };
      arrows.push(a);
      if (show.includes(phys)) g.arrow(a.from, a.vec, `fg-arrow fg-${kind}`, { phys, kind, value, label });
    };
    add('x', 'displacement', [0, -bh * 1.25], st.x, 1, 'x');
    add('v', 'velocity', [st.x, bh * 0.95], st.v, sc.v, 'v');
    add('a', 'acceleration', [st.x, bh * 1.6], st.a, sc.a, 'a');
    add('F', 'force', [st.x - bw / 2, -bh * 0.22], -k * st.x, sc.F, 'F');   // ばねがおもりを引く・押す力：おもりのばね側の面にはたらく
    const out = { f, svg: g.svg(), facts: { arrows: arrows.filter(a => show.includes(a.phys)), all: arrows, state: st, block: { x: st.x, w: bw, h: bh }, m, k } };
    return out;
  },
  check(scene, out) {
    const errs = [];
    const { state: st, all, block, m, k } = out.facts;
    const by = Object.fromEntries(all.map(a => [a.phys, a]));
    if (!rel(st.a, -(k / m) * st.x, 1e-9, 1e-12)) errs.push(`加速度 ${st.a} が −(k/m)x = ${-(k / m) * st.x} と違います`);
    if (!rel(by.F.value, m * st.a, 1e-9, 1e-12)) errs.push('ばねの力が ma と違います（運動方程式）');
    if (Math.abs(by.F.value) > 1e-12 && Math.sign(by.F.vec[0]) !== Math.sign(by.a.vec[0])) errs.push('ばねの力と加速度の向きが違います');
    for (const a of all) checkArrow1D(a, errs);
    if (Math.abs(by.x.from[0]) > 1e-12) errs.push('変位の矢印がつり合いの位置から始まっていません');
    if (Math.abs(by.F.from[0] - (block.x - block.w / 2)) > 1e-12 || Math.abs(by.F.from[1]) > block.h / 2) errs.push('ばねの力の作用点が、おもりのばね側の面にありません');
    checkArrowsDrawn(out, errs);
    return errs;
  },
};

// 図の型 wave（進行波）・standing（定常波）（v0.7.2・Phase 2-3）
//   wave：場面 wave.traveling（p = { A, lambda, f, dir, xP }）の時刻 t の波形。振幅 A・波長 λ・進む向き（速さ v）・点 P の速度を区別して描く
//     検査：描いた波形がモデルの y(x, t) と一致、描いた λ（隣の山の間隔）＝ λ、振幅＝ A、進む向き＝ dir、
//           点 P の速度の向きが「波形を進む向きに少しずらしたときの変位の変化」と一致（v_y = −v ∂y/∂x）、位相（x = 0 の変位）
//   standing：場面 wave.standing（p = { L, n, v, A }）。節・腹・包絡線（±2A|sin kx|）
//     検査：節の数 n + 1・間隔 L/n、両端が節（固定端）、節の変位 0、包絡線の最大 2A、波形が包絡線の内側
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, close, rel } from './check.js';
import { XMAX } from '../sim/models/waves/traveling.js';
export const FILE_VERSION = '0.7.2';

const polyPoints = (svg, phys) => {
  const m = svg.match(new RegExp(`<path class="[^"]*" d="([^"]+)" data-phys="${phys}"`));
  if (!m) return null;
  return m[1].split(/(?=[ML])/).map(s => s.slice(1).trim().split(/\s+/).map(Number));
};

export const traveling = {
  type: 'wave',
  sims: ['wave.traveling'],
  render(scene) {
    const p = scene.p, t = scene.t, snap = scene.snapshot(t), dir = Math.sign(p.dir || 1);
    const f = frame({ xmin: 0, xmax: XMAX, ymin: -p.A * 1.9, ymax: p.A * 1.9, stretch: true }, 520, 220, 26);
    const G = new Fig(f, { label: `時刻 ${num(t)} s の波形：振幅 ${num(p.A)} m、波長 ${num(p.lambda)} m、${dir > 0 ? '+x' : '−x'} 向きに速さ ${num(p.f * p.lambda)} m/s で進む` });
    G.line([0, 0], [XMAX, 0], 'fg-axis');
    G.text([XMAX, 0], 'x', 'fg-label fg-sym', { dx: -10, dy: 14 });
    G.path(snap.x.map((x, i) => [x, snap.y[i]]), 'fg-wave', { 'data-phys': 'waveform' });
    // 山（極大）の位置：描いた点列から読む
    const crests = [];
    for (let i = 1; i < snap.y.length - 1; i++) if (snap.y[i] >= snap.y[i - 1] && snap.y[i] > snap.y[i + 1] && snap.y[i] > 0.9 * p.A) crests.push(snap.x[i]);
    const arrows = [];
    const add = (phys, kind, from, vec, value, label, cls) => { const a = { phys, kind, from, vec, value }; arrows.push(a); G.arrow(from, vec, cls, { phys, kind, value, label }); };
    if (crests.length) add('A', 'amplitude', [crests[0], 0], [0, p.A], p.A, 'A', 'fg-arrow fg-dim');
    let lam = null;
    if (crests.length >= 2) {
      lam = crests[1] - crests[0];
      G.line([crests[0], p.A * 1.35], [crests[1], p.A * 1.35], 'fg-dim', { 'data-phys': 'lambda', 'data-value': lam });
      G.text([(crests[0] + crests[1]) / 2, p.A * 1.35], 'λ', 'fg-label fg-sym', { anchor: 'middle', dy: -5 });
    }
    const v = p.f * p.lambda * dir;
    add('v', 'propagation', [XMAX / 2, -p.A * 1.5], [dir * XMAX * 0.12, 0], v, 'v', 'fg-arrow fg-velocity');
    const st = scene.state(t);
    G.circle([p.xP, st.yP], 4, 'fg-point', { 'data-phys': 'P' });
    G.text([p.xP, st.yP], 'P', 'fg-label', { dx: 6, dy: -6 });
    const sv = p.A * 0.8 / (p.A * 2 * Math.PI * p.f);
    add('vP', 'velocity', [p.xP, st.yP], [0, st.vP * sv], st.vP, null, 'fg-arrow fg-velocity');
    return { f, svg: G.svg(), facts: { arrows, crests, lambda: lam, state: st, p, t, dir } };
  },
  check(scene, out) {
    const errs = [], { p, t, crests, lambda, state: st, arrows, dir } = out.facts, model = scene.model;
    const pts = polyPoints(out.svg, 'waveform');
    if (!pts) errs.push('波形がありません');
    else {
      let worst = 0;
      for (const [sx, sy] of pts.filter((_, i) => i % 10 === 0)) {
        const x = (sx - out.f.X(0)) / out.f.kx, y = (out.f.Y(0) - sy) / out.f.ky;
        worst = Math.max(worst, Math.abs(y - model.y(p, x, t)));
      }
      if (worst > 0.01 * p.A + 2 / out.f.ky) errs.push(`描いた波形がモデルの y(x, t) と違います（ずれ ${worst}）`);
    }
    const dx = XMAX / 240;
    if (lambda == null) errs.push('波長が図にありません（山が2つ見えない）');
    else if (!close(lambda, p.lambda, 1.5 * dx)) errs.push(`描いた波長 ${lambda} が λ = ${p.lambda} と違います`);
    const by = Object.fromEntries(arrows.map(a => [a.phys, a]));
    if (by.A && !rel(by.A.vec[1], p.A, 1e-9)) errs.push('振幅の矢印が A と違います');
    if (crests.length && Math.abs(Math.max(...crests.map(x => model.y(p, x, t)))) > p.A * 1.0001) errs.push('山の高さが振幅を超えています');
    if (Math.sign(by.v.vec[0]) !== dir || !rel(by.v.value, p.f * p.lambda * dir, 1e-9)) errs.push('進む向き・速さの矢印が dir・fλ と違います');
    // 点 P の速度：波形を進む向きに少しずらすと、P の変位がどちらに変わるか（v_y = −v ∂y/∂x）
    const h = p.lambda / 1000, slope = (model.y(p, p.xP + h, t) - model.y(p, p.xP - h, t)) / (2 * h);
    const vyFromShape = -p.f * p.lambda * dir * slope;
    if (Math.abs(vyFromShape) > 1e-6 * p.A * p.f && Math.sign(vyFromShape) !== Math.sign(by.vP.vec[1])) errs.push('点 P の速度の向きが、波の進む向きと波形から決まる向きと逆です');
    if (!close(vyFromShape, st.vP, 1e-3 * p.A * 2 * Math.PI * p.f)) errs.push(`点 P の速度 ${st.vP} が −v ∂y/∂x = ${vyFromShape} と違います`);
    checkArrowsDrawn(out, errs);
    return errs;
  },
};

export const standing = {
  type: 'standing',
  sims: ['wave.standing'],
  render(scene) {
    const p = scene.p, t = scene.t, snap = scene.snapshot(t), model = scene.model, lam = model.lam(p);
    const f = frame({ xmin: 0, xmax: p.L, ymin: -p.A * 2.9, ymax: p.A * 2.9, stretch: true }, 520, 220, 26);
    const G = new Fig(f, { label: `弦の ${p.n} 倍振動（長さ ${num(p.L)} m、波長 ${num(lam)} m）：節 ${p.n + 1} 個、腹 ${p.n} 個` });
    G.line([0, 0], [p.L, 0], 'fg-axis');
    const env = snap.x.map(x => 2 * p.A * Math.abs(Math.sin(2 * Math.PI * x / lam)));
    G.path(snap.x.map((x, i) => [x, env[i]]), 'fg-env', { 'data-phys': 'envelope+' });
    G.path(snap.x.map((x, i) => [x, -env[i]]), 'fg-env', { 'data-phys': 'envelope-' });
    G.path(snap.x.map((x, i) => [x, snap.y[i]]), 'fg-wave', { 'data-phys': 'waveform' });
    const nodes = model.nodes(p), antis = [];
    for (let k = 0; k < p.n; k++) antis.push((k + 0.5) * p.L / p.n);
    nodes.forEach((x, i) => { G.circle([x, 0], 3.5, 'fg-node', { 'data-phys': `node${i}` }); G.text([x, 0], 'N', 'fg-label fg-small', { anchor: 'middle', dy: 14 }); });
    antis.forEach((x, i) => G.text([x, 2 * p.A], '腹', 'fg-label fg-small', { anchor: 'middle', dy: -6 }));
    G.line([0, -p.A * 2.4], [0, p.A * 2.4], 'fg-ground', { 'data-phys': 'fixed0' });
    G.line([p.L, -p.A * 2.4], [p.L, p.A * 2.4], 'fg-ground', { 'data-phys': 'fixed1' });
    return { f, svg: G.svg(), facts: { arrows: [], nodes, antis, env, snap, p, lam } };
  },
  check(scene, out) {
    const errs = [], { nodes, antis, env, snap, p, lam } = out.facts;
    if (nodes.length !== p.n + 1) errs.push(`節の数 ${nodes.length} が n + 1 = ${p.n + 1} と違います`);
    if (!close(nodes[0], 0, 1e-9) || !close(nodes[nodes.length - 1], p.L, 1e-9)) errs.push('両端（固定端）が節になっていません');
    for (let i = 1; i < nodes.length; i++) if (!close(nodes[i] - nodes[i - 1], lam / 2, 1e-9)) errs.push('節の間隔が λ/2 ではありません');
    if (!rel(lam, 2 * p.L / p.n, 1e-12)) errs.push('波長が 2L/n ではありません');
    for (const x of nodes) { const y = scene.model.snapshot(p, scene.t); let j = 0; while (j < y.x.length - 1 && y.x[j] < x - 1e-12) j++; if (Math.abs(y.y[j]) > 1e-6 * p.A + 2 * p.A * Math.PI * (p.L / (y.x.length - 1)) / lam * 2) errs.push(`節 x = ${x} の変位が 0 ではありません`); }
    const emax = Math.max(...env);
    if (!close(emax, 2 * p.A, 2 * p.A * 0.01)) errs.push(`包絡線の最大 ${emax} が 2A と違います`);
    snap.y.forEach((y, i) => { if (Math.abs(y) > env[i] + 1e-9 * p.A) errs.push(`x = ${snap.x[i]} の変位が包絡線の外です`); });
    for (const x of antis) if (!close(2 * p.A * Math.abs(Math.sin(2 * Math.PI * x / lam)), 2 * p.A, 1e-9)) errs.push('腹の位置で振幅が 2A になっていません');
    if (!polyPoints(out.svg, 'waveform')) errs.push('波形がありません');
    return errs.slice(0, 10);
  },
};

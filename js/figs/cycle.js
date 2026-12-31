// 図の型 cycle：熱力学サイクルの P-V 図（v0.7.3・Phase 2-4 第2段階。設計 §3-8）
//   場面 thermo.cycle のモデルの cycle(p)（状態・過程・W・Q・ΔU）だけから描く。図の座標を別に持たない
//   軸は A の圧力・体積を単位にする（P₀ = P_A、V₀ = V_A。問題が文字式のときも、比は問題の図どおり）
//   描くもの：各過程の経路と向きの矢印、状態の名前、囲む面積（正味の仕事。時計回りは正）、熱の出入り（吸収は経路へ入る矢印・放出は出る矢印、断熱は無し）
//   検査（図の整合。物理の収支そのものは tests/cycle.test.mjs のモデルのテスト）：
//     - 描いた過程（始点・終点・種類・W・Q）がモデルの cycle(p) と一致、経路の両端が状態の点
//     - 向きの矢印が経路の進む向き（始点 → 終点）
//     - 囲む面積の値と符号＝正味の仕事（時計回り ⇔ W > 0）
//     - 熱の矢印：Q > 0 なら入る、Q < 0 なら出る、|Q| ≈ 0（断熱）なら無し
//     - 状態の名前の位置＝状態の (V, P)
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, close } from './check.js';
import { cycle, pathWork } from '../sim/models/thermo/cycle.js';
export const FILE_VERSION = '0.7.3';
const KN = { isochoric: '定積', isobaric: '定圧', isothermal: '等温', adiabatic: '断熱' };
const mult = (x, s) => { const r = Math.round(x); return Math.abs(x - r) < 1e-9 ? (r === 1 ? s : `${r}${s}`) : `${num(x)}${s}`; };

export default {
  type: 'cycle',
  sims: ['thermo.cycle'],
  render(scene, { heat = true } = {}) {
    const p = scene.p, c = cycle(p);
    const P0 = c.states[0].P, V0 = c.states[0].V, U0 = P0 * V0;
    const pts = c.processes.flatMap(x => x.path.map(([V, P]) => [V / V0, P / P0]));
    const Vm = Math.max(...pts.map(q => q[0])), Pm = Math.max(...pts.map(q => q[1]));
    const fr = frame({ xmin: -0.3 * Vm, xmax: 1.45 * Vm, ymin: -0.16 * Pm, ymax: 1.5 * Pm, stretch: true }, 480, 350, 30);
    const G = new Fig(fr, { label: `P-V 図のサイクル（${c.processes.map(x => `${x.from}→${x.to} ${KN[x.kind]}`).join('、')}）。正味の仕事 ${num(c.W / U0)} P₀V₀、吸収した熱 ${num(c.Qin / U0)} P₀V₀` });
    G.line([0, 0], [1.25 * Vm, 0], 'fg-axis'); G.line([0, 0], [0, 1.22 * Pm], 'fg-axis');
    G.text([1.25 * Vm, 0], 'V', 'fg-label', { anchor: 'end', dy: 30 }); G.text([0, 1.22 * Pm], 'P', 'fg-label', { dx: -14, dy: 6 });
    // 目盛り：状態の V・P（P₀・V₀ の倍数）
    // 近すぎる目盛りの名前は省く（V₀・P₀ は必ず出す）
    const ticks = (vals, px, minGap) => { const out = []; for (const v of [1, ...vals.filter(x => x !== 1).sort((a, b) => a - b)]) if (out.every(u => Math.abs(px(u) - px(v)) >= minGap)) out.push(v); return out; };
    for (const v of [...new Set(c.states.map(s => +(s.V / V0).toPrecision(12)))]) G.line([v, 0], [v, -0.025 * Pm], 'fg-axis');
    for (const v of ticks([...new Set(c.states.map(s => +(s.V / V0).toPrecision(12)))], (x) => fr.X(x), 44)) G.text([v, 0], mult(v, 'V₀'), 'fg-label fg-small', { anchor: 'middle', dy: 16 });
    for (const q of [...new Set(c.states.map(s => +(s.P / P0).toPrecision(12)))]) G.line([0, q], [-0.02 * Vm, q], 'fg-axis');
    for (const q of ticks([...new Set(c.states.map(s => +(s.P / P0).toPrecision(12)))], (y) => fr.Y(y), 14)) G.text([0, q], mult(q, 'P₀'), 'fg-label fg-small', { anchor: 'end', dx: -6, dy: 4 });
    // 囲む面積（正味の仕事）
    G.path(pts, c.W >= 0 ? 'fg-work fg-work-pos' : 'fg-work fg-work-neg', { 'data-phys': 'net-work', 'data-value': c.W }, true);
    const cx = pts.reduce((s, q) => s + q[0], 0) / pts.length, cy = pts.reduce((s, q) => s + q[1], 0) / pts.length;
    G.text([cx, cy], `W = ${c.W < 0 ? '−' : ''}${num(Math.abs(c.W) / U0)}`, 'fg-label fg-small fg-halo', { anchor: 'middle', dy: 4 });
    G.text([-0.3 * Vm, 1.5 * Pm], heat ? '熱 Q（吸収 ＋・放出 −）と仕事 W は P₀V₀ を単位' : '仕事 W は P₀V₀ を単位', 'fg-label fg-small', { dy: 0, dx: 2 });
    const arrows = [];
    c.processes.forEach((x, i) => {
      G.path(x.path.map(([V, P]) => [V / V0, P / P0]), 'fg-process', { 'data-phys': `proc${i}`, 'data-from': x.from, 'data-to': x.to, 'data-kind': x.kind, 'data-W': x.W, 'data-Q': x.Q });
      // 向きの矢印（経路の中ほど。画面で一定の長さ）
      const m = Math.floor(x.path.length / 2), a = x.path[m - 2], b = x.path[m + 2];
      const sx = (b[0] - a[0]) / V0 * fr.kx, sy = (b[1] - a[1]) / P0 * fr.ky, sl = Math.hypot(sx, sy) || 1;
      const L = 16, from = [x.path[m][0] / V0 - (sx / sl) * L / 2 / fr.kx, x.path[m][1] / P0 - (sy / sl) * L / 2 / fr.ky];
      const ar = { phys: `dir${i}`, kind: 'direction', from, vec: [(sx / sl) * L / fr.kx, (sy / sl) * L / fr.ky], value: i };
      arrows.push(ar); G.arrow(ar.from, ar.vec, 'fg-arrow fg-process-dir', { phys: ar.phys, kind: ar.kind, value: ar.value });
      // 熱の出入り：経路の外側（サイクルの重心から離れる向き）に、吸収は入る・放出は出る矢印
      if (heat && Math.abs(x.Q) > 1e-9 * U0) {
        let nx = -sy / sl, ny = sx / sl;                                    // 画面での法線
        const mx = x.path[m][0] / V0, my = x.path[m][1] / P0;
        if (nx * (mx - cx) * fr.kx + ny * (my - cy) * fr.ky < 0) { nx = -nx; ny = -ny; }   // 外向きに
        const D = 30, out = x.Q < 0;
        const tip = [mx + nx * 6 / fr.kx, my + ny * 6 / fr.ky], far = [mx + nx * (6 + D) / fr.kx, my + ny * (6 + D) / fr.ky];
        const h = out ? { from: tip, vec: [far[0] - tip[0], far[1] - tip[1]] } : { from: far, vec: [tip[0] - far[0], tip[1] - far[1]] };
        const ha = { phys: `heat${i}`, kind: out ? 'heat-out' : 'heat-in', ...h, value: x.Q };
        arrows.push(ha); G.arrow(ha.from, ha.vec, `fg-arrow fg-${ha.kind}`, { phys: ha.phys, kind: ha.kind, value: ha.value });
        G.text(far, `${x.Q > 0 ? '+' : '−'}${num(Math.abs(x.Q) / U0)}`, 'fg-label fg-small fg-halo', { anchor: nx >= 0 ? 'start' : 'end', dx: nx >= 0 ? 4 : -4, dy: ny > 0.5 ? -4 : ny < -0.5 ? 14 : 4 });
      }
    });
    for (const s of c.states) { G.circle([s.V / V0, s.P / P0], 3.5, 'fg-state', { 'data-phys': `state${s.name}`, 'data-V': s.V, 'data-P': s.P }); G.text([s.V / V0, s.P / P0], s.name, 'fg-label fg-halo', { dx: -12, dy: -6 }); }
    return { f: fr, svg: G.svg(), facts: { states: c.states, processes: c.processes, W: c.W, Qin: c.Qin, P0, V0, arrows } };
  },
  check(scene, out) {
    const errs = [], F = out.facts, c = cycle(scene.p), U0 = F.P0 * F.V0, tol = 1e-9 * Math.max(...c.states.map(s => s.P * s.V));
    // 描いた過程とモデルの一致
    if (F.processes.length !== c.processes.length) errs.push('過程の数がモデルと違います');
    F.processes.forEach((x, i) => {
      const m = c.processes[i];
      if (!m || x.from !== m.from || x.to !== m.to || x.kind !== m.kind || Math.abs(x.W - m.W) > tol || Math.abs(x.Q - m.Q) > tol) errs.push(`過程 ${x.from}→${x.to} がモデルの過程（${m ? `${m.from}→${m.to}` : 'なし'}）と違います`);
      const d = out.svg.match(new RegExp(`data-phys="proc${i}" data-from="([A-D])" data-to="([A-D])" data-kind="(\\w+)" data-W="([^"]+)" data-Q="([^"]+)"`));
      if (!d || d[1] !== x.from || d[2] !== x.to || d[3] !== x.kind || Math.abs(+d[4] - x.W) > tol || Math.abs(+d[5] - x.Q) > tol) errs.push(`描いた過程 ${i} の始点・終点・種類・W・Q が事実と違います`);
      const s1 = F.states.find(s => s.name === x.from), s2 = F.states.find(s => s.name === x.to), a = x.path[0], b = x.path[x.path.length - 1];
      if (!s1 || !s2 || !close(a[0], s1.V, 1e-9 * s1.V) || !close(a[1], s1.P, 1e-9 * s1.P) || !close(b[0], s2.V, 1e-9 * s2.V) || !close(b[1], s2.P, 1e-9 * s2.P)) errs.push(`過程 ${x.from}→${x.to} の経路の両端が状態の点と違います`);
      // 向きの矢印
      const ar = F.arrows.find(q => q.phys === `dir${i}`), m2 = Math.floor(x.path.length / 2), u = [x.path[m2 + 1][0] - x.path[m2 - 1][0], x.path[m2 + 1][1] - x.path[m2 - 1][1]];
      if (!ar || ar.vec[0] * u[0] / F.V0 * 1e6 + ar.vec[1] * u[1] / F.P0 * 1e6 <= 0) errs.push(`過程 ${x.from}→${x.to} の向きの矢印が、経路の進む向きと逆です`);
      // 熱の矢印
      const ha = F.arrows.find(q => q.phys === `heat${i}`);
      if (Math.abs(x.Q) <= 1e-9 * U0) { if (ha) errs.push(`熱の出入りが無い過程 ${x.from}→${x.to}（${x.kind === 'adiabatic' ? '断熱' : 'Q = 0'}）に熱の矢印があります`); }
      else if (ha && ha.kind !== (x.Q > 0 ? 'heat-in' : 'heat-out')) errs.push(`過程 ${x.from}→${x.to} の熱の矢印が Q の符号（${x.Q > 0 ? '吸収' : '放出'}）と逆です`);
    });
    // 囲む面積
    const wDrawn = out.svg.match(/data-phys="net-work" data-value="([^"]+)"/), area = F.processes.reduce((s, x) => s + pathWork(x.path), 0);
    if (!wDrawn || Math.abs(+wDrawn[1] - F.W) > tol || Math.abs(area - F.W) > 1e-7 * Math.abs(U0) || Math.abs(F.W - c.W) > tol) errs.push('囲む面積の値が、正味の仕事（∮P dV）と違います');
    const cls = out.svg.match(/class="fg-work (fg-work-pos|fg-work-neg)" d="[^"]*" data-phys="net-work"/);
    if (!cls || (cls[1] === 'fg-work-pos') !== (F.W >= 0)) errs.push('囲む面積の塗り（正・負）が正味の仕事の符号と違います');
    for (const s of F.states) { const d = out.svg.match(new RegExp(`data-phys="state${s.name}" data-V="([^"]+)" data-P="([^"]+)"`)); if (!d || !close(+d[1], s.V, 1e-9 * s.V) || !close(+d[2], s.P, 1e-9 * s.P)) errs.push(`状態 ${s.name} の位置が (V, P) と違います`); }
    checkArrowsDrawn(out, errs);
    return errs;
  },
};

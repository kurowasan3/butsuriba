// 図の型 pv：理想気体の状態変化の P-V 図（v0.7.2・Phase 2-3）
//   場面 thermo.pv（p = { proc：0 等温・1 定圧・2 定積・3 断熱, ratio }）の状態 state(p, s)（s = 0〜1）から描く
//   状態量（はじめ A・終わり B の P, V, T）と、過程の向き（矢印）、仕事（経路と V 軸の間の面積。正負で塗りを変える）、比べる等温線（点線）を区別する
//   検査：経路の各点で PV = nRT、過程の種類ごとの関係（等温 T 一定・定圧 P 一定・定積 V 一定・断熱 PV^γ 一定）、
//         矢印の向き＝変化の向き（A → B）、面積の符号＝仕事 W の符号、等温線の上で PV 一定、描いた経路がモデルと一致
import { Fig, frame, num } from './svg.js';
import { close, rel } from './check.js';
import { R, N, GAMMA } from '../sim/models/thermo/pv.js';
export const FILE_VERSION = '0.7.2';
const NAMES = ['等温変化', '定圧変化', '定積変化', '断熱変化'];
const PS = 1e5, VS = 1e-3;   // 表示の単位：×10⁵ Pa・×10⁻³ m³

export default {
  type: 'pv',
  sims: ['thermo.pv'],
  render(scene) {
    const p = scene.p, model = scene.model, proc = Math.round(p.proc);
    const path = [];
    for (let i = 0; i <= 60; i++) { const s = i / 60, st = model.state(p, s); path.push({ s, ...st }); }
    const A = path[0], B = path[path.length - 1];
    const Vmax = Math.max(...path.map(q => q.V)) / VS * 1.25, Pmax = Math.max(...path.map(q => q.P)) / PS * 1.3;
    const fr = frame({ xmin: -Vmax * 0.12, xmax: Vmax, ymin: -Pmax * 0.12, ymax: Pmax, stretch: true }, 480, 330, 30);
    const G = new Fig(fr, { label: `P-V 図（${NAMES[proc]}）：A（${num(A.P)} Pa, ${num(A.V)} m³, ${num(A.T)} K）から B（${num(B.P)} Pa, ${num(B.V)} m³, ${num(B.T)} K）へ。気体がした仕事 ${num(B.W)} J` });
    G.line([0, 0], [Vmax, 0], 'fg-axis'); G.line([0, 0], [0, Pmax], 'fg-axis');
    G.text([Vmax, 0], 'V [×10⁻³ m³]', 'fg-label fg-small', { anchor: 'end', dy: 16 });
    G.text([0, Pmax], 'P [×10⁵ Pa]', 'fg-label fg-small', { dx: 4, dy: 4 });
    // 仕事：経路と V 軸の間（V が増えれば正＝塗り、減れば負＝斜線）
    const W = B.W;
    if (Math.abs(B.V - A.V) > 1e-12) G.path([[A.V / VS, 0], ...path.map(q => [q.V / VS, q.P / PS]), [B.V / VS, 0]], W >= 0 ? 'fg-work fg-work-pos' : 'fg-work fg-work-neg', { 'data-phys': 'work', 'data-value': W }, true);
    // 比べる等温線（A を通る）
    const iso = [];
    for (let i = 0; i <= 50; i++) { const V = (Vmax * 0.15 + (Vmax * 0.95 - Vmax * 0.15) * i / 50) * VS; iso.push([V / VS, N * R * A.T / V / PS]); }
    G.path(iso.filter(([, P]) => P <= Pmax * 0.98), 'fg-iso', { 'data-phys': 'isotherm', 'data-T': A.T });
    G.path(path.map(q => [q.V / VS, q.P / PS]), 'fg-process', { 'data-phys': 'process', 'data-proc': proc });
    // 向きの矢印（変化の途中、s = 0.5 のところで A → B の向き）
    const m0 = path[29], m1 = path[31];
    // 向きは画面の上で長さ 28px にそろえる（縦と横の縮尺が違うので、世界座標に戻して描く）
    const px = [(m1.V - m0.V) / VS * fr.kx, (m1.P - m0.P) / PS * fr.ky], Lp = Math.hypot(px[0], px[1]) || 1;
    const vec = [px[0] / Lp * 28 / fr.kx, px[1] / Lp * 28 / fr.ky];
    const off = [0, 12 / fr.ky];   // 経路から少し上に離す
    G.arrow([path[30].V / VS - vec[0] / 2 + off[0], path[30].P / PS - vec[1] / 2 + off[1]], vec, 'fg-arrow fg-proc-dir', { phys: 'direction', kind: 'process' });
    for (const [q, nm] of [[A, 'A'], [B, 'B']]) { G.circle([q.V / VS, q.P / PS], 4, 'fg-state', { 'data-phys': `state-${nm}`, 'data-P': q.P, 'data-V': q.V, 'data-T': q.T }); G.text([q.V / VS, q.P / PS], nm, 'fg-label', { dx: 7, dy: -7 }); }
    G.text([Vmax * 0.98, Pmax * 0.92], NAMES[proc], 'fg-label', { anchor: 'end' });
    return { f: fr, svg: G.svg(), facts: { arrows: [{ phys: 'direction', kind: 'process', from: null, vec, value: null }], path, A, B, W, proc } };
  },
  check(scene, o) {
    const errs = [], { path, A, B, W, proc } = o.facts, model = scene.model, p = scene.p;
    for (const q of path) {
      if (!rel(q.P * q.V, N * R * q.T, 1e-9)) { errs.push(`状態方程式 PV = nRT が成り立たない点があります（s = ${q.s}）`); break; }
      const m = model.state(p, q.s);
      if (!rel(m.P, q.P, 1e-12) || !rel(m.V, q.V, 1e-12)) { errs.push('描いた経路がモデルの状態と違います'); break; }
    }
    const k = (q) => [q.T, q.P, q.V, q.P * Math.pow(q.V, GAMMA)][proc];
    if (path.some(q => !rel(k(q), k(A), 1e-9))) errs.push(`${NAMES[proc]}なのに、一定のはずの量が変わっています`);
    const d = o.facts.arrows[0].vec, dV = B.V - A.V, dP = B.P - A.P;
    if (Math.abs(dV) > 1e-12 && Math.sign(d[0]) !== Math.sign(dV)) errs.push('向きの矢印が、変化の向き（A → B の体積の増減）と逆です');
    if (Math.abs(dV) <= 1e-12 && Math.abs(dP) > 1e-12 && Math.sign(d[1]) !== Math.sign(dP)) errs.push('向きの矢印が、変化の向き（A → B の圧力の増減）と逆です');
    // 面積＝仕事：経路に沿って ∫P dV を数え直し、W と符号・大きさを比べる
    let area = 0;
    for (let i = 1; i < path.length; i++) area += 0.5 * (path[i].P + path[i - 1].P) * (path[i].V - path[i - 1].V);
    if (!close(area, W, 0.01 * Math.max(1, Math.abs(W)))) errs.push(`P-V 図の面積 ${area} J が仕事 W = ${W} J と違います`);
    const drawnW = o.svg.match(/class="fg-work (fg-work-pos|fg-work-neg)"/);
    if (drawnW && (drawnW[1] === 'fg-work-pos') !== (W >= 0)) errs.push('仕事の塗り（正・負）が W の符号と違います');
    const sA = o.svg.match(/data-phys="state-A" data-P="([^"]+)" data-V="([^"]+)" data-T="([^"]+)"/);
    if (!sA || !rel(+sA[1] * +sA[2], N * R * +sA[3], 1e-6)) errs.push('状態 A の書き込みが状態方程式と合いません');
    return errs;
  },
};

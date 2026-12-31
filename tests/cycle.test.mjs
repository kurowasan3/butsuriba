// 熱力学サイクル thermo.cycle の物理モデルのテスト（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-8）
//   図の整合のテスト（図の型 cycle）は tests/figs.test.mjs に分けている
//   符号の約束：W＝気体が外部にした仕事、Q＝気体が吸収した熱、ΔU = Q − W
//   1. どの形・向き・比熱でも：状態方程式・過程の連続・第一法則・ΣΔU = 0・ΣW = ∮P dV・ΣQ = ΣW（整合の検査 consistency、CI と同じ）
//   2. 過程ごと：等温 ΔU = 0（PV 一定）、定積 W = 0、定圧 W = PΔV、断熱 Q = 0 かつ PV^γ 一定（経路に沿って dU = −P dV を数値で積分しても一致）
//   3. 閉じた経路の面積を、過程の式を使わない多角形の面積（シューレースの式）でも求めて W と比べる
//   4. 向き：逆回りで W と各過程の Q・W・ΔU の符号が反転（時計回り ⇔ W > 0）
//   5. 既知の結果：#9（長方形）W = P₀V₀・Q_入 = 13/2 P₀V₀・e = 2/13、カルノー e = 1 − T_C/T_H、オットー e = 1 − r_c^{1−γ}、
//      どの形も e ≤ 同じ最高・最低温度のカルノー効率
//   6. わざと誤らせたデータ（状態の圧力だけ変える・終点と次の始点の不一致・Q の符号反転・面積と仕事のずれ・断熱に熱・ΣΔU ≠ 0 など）を見つける
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import model, { cycle, consistency, pathWork, states } from '../js/sim/models/thermo/cycle.js';
import { toModel, merge } from '../js/sim/core/params.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const sim = sims['thermo.cycle'];
const P = (o = {}) => toModel(sim, { ...merge(sim), ...o });
const CASES = [];
for (const shape of [0, 1, 2]) for (const dir of [1, -1]) for (const cv of [1.5, 2.5]) CASES.push({ shape, dir, cv });
CASES.push({ shape: 0, rP: 0.4, rV: 3 }, { shape: 0, rP: 7, rV: 1.2, PA: 3, VA: 20 }, { shape: 1, rT: 0.05, rV: 10 }, { shape: 1, rT: 0.95, rV: 1.05 }, { shape: 2, rc: 20, rP: 10 }, { shape: 2, rc: 1.1, rP: 0.5 });
// 多角形の面積（シューレース。時計回りが正になるように −）
const shoelace = (pts) => { let s = 0; for (let k = 0; k < pts.length; k++) { const [x1, y1] = pts[k], [x2, y2] = pts[(k + 1) % pts.length]; s += x1 * y2 - x2 * y1; } return -s / 2; };

for (const o of CASES) {
  const p = P(o), c = cycle(p), tag = JSON.stringify(o), U = Math.max(...c.states.map(s => s.P * s.V)), g = 1 + 1 / p.cv;
  const e = consistency(c, p);
  ok(e.length === 0, `${tag}：整合の検査を通る ${e.join(' / ')}`);
  ok(c.states.every(s => rel(s.P * s.V, p.n * p.R * s.T, 1e-12)), `${tag}：各状態で PV = nRT`);
  ok(c.processes.every((x, i) => x.to === c.processes[(i + 1) % 4].from) && c.processes[3].to === c.processes[0].from, `${tag}：前の過程の終点＝次の過程の始点（閉じている）`);
  ok(c.processes.every(x => Math.abs(x.dU - (x.Q - x.W)) < 1e-12 * U), `${tag}：各過程で ΔU = Q − W`);
  const sdU = c.processes.reduce((s, x) => s + x.dU, 0), sQ = c.processes.reduce((s, x) => s + x.Q, 0);
  ok(Math.abs(sdU) < 1e-12 * U && Math.abs(sQ - c.W) < 1e-12 * U, `${tag}：ΣΔU = 0、ΣQ = ΣW`);
  // 2. 過程ごと
  for (const x of c.processes) {
    const s1 = c.states.find(s => s.name === x.from), s2 = c.states.find(s => s.name === x.to);
    if (x.kind === 'isothermal') ok(x.dU === 0 && rel(s1.T, s2.T, 1e-12) && rel(x.W, s1.P * s1.V * Math.log(s2.V / s1.V), 1e-12), `${tag} ${x.from}→${x.to}：等温 ΔU = 0、W = nRT ln(V₂/V₁)`);
    if (x.kind === 'isochoric') ok(x.W === 0 && s1.V === s2.V && rel(x.Q, x.dU, 1e-12), `${tag} ${x.from}→${x.to}：定積 W = 0、Q = ΔU`);
    if (x.kind === 'isobaric') ok(s1.P === s2.P && rel(x.W, s1.P * (s2.V - s1.V), 1e-12), `${tag} ${x.from}→${x.to}：定圧 W = PΔV`);
    if (x.kind === 'adiabatic') {
      ok(x.Q === 0 && rel(s1.P * s1.V ** g, s2.P * s2.V ** g, 1e-12) && rel(s1.T * s1.V ** (g - 1), s2.T * s2.V ** (g - 1), 1e-12), `${tag} ${x.from}→${x.to}：断熱 Q = 0、PV^γ・TV^{γ−1} 一定`);
      // 断熱の関係式が第一法則と合う：経路に沿って −∫P dV（数値）＝ ΔU = c_v Δ(PV)
      ok(Math.abs(-pathWork(x.path) - p.cv * (s2.P * s2.V - s1.P * s1.V)) < 1e-8 * U, `${tag} ${x.from}→${x.to}：断熱の経路で −∫P dV（数値）＝ C_V nΔT（状態の関係式と第一法則が合う）`);
    }
  }
  // 3. 多角形の面積（細かい経路の点を結ぶ。過程の式を使わない）
  const pts = c.processes.flatMap(x => x.path.slice(0, -1));
  ok(Math.abs(shoelace(pts) - c.W) < 2e-4 * Math.abs(c.W) + 1e-9 * U, `${tag}：囲む多角形の面積 ${shoelace(pts).toPrecision(6)} ≈ W = ${c.W.toPrecision(6)}（時計回りが正）`);
}
// 4. 向き
for (const shape of [0, 1, 2]) {
  const a = cycle(P({ shape, dir: 1 })), b = cycle(P({ shape, dir: -1 }));
  ok(rel(a.W, -b.W, 1e-12) && a.W > 0, `形 ${shape}：逆回りで正味の仕事の符号が反転（${a.W.toFixed(3)} → ${b.W.toFixed(3)} J）`);
  const byPair = (c, f, t) => c.processes.find(x => x.from === f && x.to === t);
  ok(a.processes.every(x => { const y = byPair(b, x.to, x.from); return y && rel(y.Q, -x.Q, 1e-12) || Math.abs(x.Q) < 1e-12 && Math.abs(y.Q) < 1e-12; }) && a.processes.every(x => { const y = byPair(b, x.to, x.from); return rel(y.W, -x.W, 1e-12) || (x.W === 0 && y.W === 0); }), `形 ${shape}：逆回りでは、各過程の Q・W の符号が反転`);
  ok(rel(b.Qin, -a.Qout, 1e-12), `形 ${shape}：逆回りで吸収する熱＝順回りで放出する熱`);
  const pa = a.processes.flatMap(x => x.path.slice(0, -1)), pb = b.processes.flatMap(x => x.path.slice(0, -1));
  ok(shoelace(pa) > 0 && shoelace(pb) < 0, `形 ${shape}：時計回り（P-V 図）⇔ W > 0`);
}
// 5. 既知の結果
{
  const c = cycle(P({ shape: 0, rP: 2, rV: 2, cv: 1.5 })), u = 1e5 * 1e-3;
  ok(rel(c.W, u, 1e-12) && rel(c.Qin, 6.5 * u, 1e-12) && rel(c.e, 2 / 13, 1e-12), `#9：W = P₀V₀、Q_入 = 13/2 P₀V₀、e = 2/13（${c.e.toFixed(5)}）`);
  const q = Object.fromEntries(c.processes.map(x => [`${x.from}${x.to}`, x.Q / u]));
  ok(rel(q.AB, 1.5, 1e-12) && rel(q.BC, 5, 1e-12) && rel(q.CD, -3, 1e-12) && rel(q.DA, -2.5, 1e-12), `#9：各過程の熱 A→B +3/2・B→C +5・C→D −3・D→A −5/2（P₀V₀ を単位）`);
  for (const [rP, rV] of [[2, 2], [3, 1.5], [1.2, 4]]) ok(rel(cycle(P({ shape: 0, rP, rV })).W, (rP - 1) * (rV - 1) * u, 1e-12), `長方形 rP = ${rP}・rV = ${rV}：W = (rP − 1)(rV − 1)P₀V₀`);
  for (const [rT, cv] of [[0.5, 1.5], [0.3, 2.5], [0.9, 1.5]]) { const k = cycle(P({ shape: 1, rT, cv, rV: 2.5 })); ok(rel(k.e, 1 - rT, 1e-12) && rel(k.e, k.eCarnot, 1e-12), `カルノー T_C/T_H = ${rT}・c_v = ${cv}：e = 1 − T_C/T_H = ${k.e.toFixed(4)}`); }
  for (const [rc, rP, cv] of [[8, 2, 1.5], [8, 5, 1.5], [10, 3, 2.5]]) { const k = cycle(P({ shape: 2, rc, rP, cv })), g = 1 + 1 / cv; ok(rel(k.e, 1 - rc ** (1 - g), 1e-12), `オットー r_c = ${rc}・r_P = ${rP}・γ = ${g.toFixed(3)}：e = 1 − r_c^{1−γ} = ${k.e.toFixed(4)}（r_P によらない）`); }
  ok(CASES.filter(o => (o.dir ?? 1) > 0).every(o => { const k = cycle(P(o)); return k.e <= k.eCarnot * (1 + 1e-12) || !(k.W > 0); }), 'どの形も、熱機関の効率は同じ最高・最低温度のカルノー効率以下');
}
// 6. わざと誤らせたデータ
{
  const p = P({ shape: 1, cv: 1.5 }), c0 = cycle(p), pr = P({ shape: 0 }), r0 = cycle(pr);
  const bad = (c, p, mut) => { const x = structuredClone(c); mut(x); return consistency(x, p); };
  const cases = [
    ['1つの状態の圧力だけを変える', r0, pr, (x) => { x.states[2].P *= 1.1; }],
    ['過程の終点を次の過程の始点と不一致にする', r0, pr, (x) => { x.processes[1].to = 'D'; }],
    ['経路の終点だけずらす', r0, pr, (x) => { const e = x.processes[0].path; e[e.length - 1] = [e[e.length - 1][0], e[e.length - 1][1] * 1.05]; }],
    ['Q の符号を反転する', r0, pr, (x) => { x.processes[1].Q = -x.processes[1].Q; }],
    ['P-V 図の面積と仕事をずらす（過程の W を 1% 増やし、Q も合わせる）', r0, pr, (x) => { const q = x.processes[1]; q.W *= 1.01; q.Q = q.dU + q.W; x.W = x.processes.reduce((s, y) => s + y.W, 0); }],
    ['正味の仕事だけずらす', r0, pr, (x) => { x.W *= 1.02; }],
    ['断熱過程に熱を与える（ΔU を合わせる）', c0, p, (x) => { const q = x.processes[1]; q.Q = 0.1 * Math.abs(q.W); q.dU = q.Q - q.W; }],
    ['閉サイクルなのに ΣΔU ≠ 0（1つの ΔU と Q をずらす）', r0, pr, (x) => { const q = x.processes[0]; q.dU *= 1.1; q.Q = q.dU + q.W; }],
    ['等温なのに ΔU ≠ 0', c0, p, (x) => { const q = x.processes[0]; q.dU = 0.05 * q.W; q.Q = q.dU + q.W; }],
    ['断熱の経路を等温の式で描く（PV^γ 一定でない）', c0, p, (x) => { const q = x.processes[1], s1 = q.path[0]; q.path = q.path.map(([V], k) => [V, k === q.path.length - 1 ? q.path[k][1] : s1[0] * s1[1] / V]); }],
    ['定積なのに仕事がある', r0, pr, (x) => { x.processes[0].W = 10; x.processes[0].Q = x.processes[0].dU + 10; }],
    ['状態方程式に合わない温度', r0, pr, (x) => { x.states[1].T *= 1.05; }],
  ];
  for (const [name, c, pp, mut] of cases) ok(bad(c, pp, mut).length > 0, `わざと誤らせたデータを見つける：${name}`);
  ok(!consistency(c0, p).length && !consistency(r0, pr).length, '（もとのデータは通る）');
}
ok(sim.status === 'ready' && model.validity(P()).some(v => v.includes('気体が外部にした仕事') && v.includes('ΔU = Q − W')), '符号の約束（W は気体が外部にした仕事、ΔU = Q − W）をモデルの注意に書く');

console.log(`cycle.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);

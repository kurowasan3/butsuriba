// 平行板コンデンサー（elm.capacitor）の検査：電気容量・電気量・電場・静電エネルギー・仕事の収支と、よく知られた結果
//   node tests/sim_capacitor.test.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildTrace } from '../js/sim/core/trace.js';
import { merge, toModel } from '../js/sim/core/params.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('✗', m); } };
const near = (a, b, rel = 1e-9, abs = 0) => Math.abs(a - b) <= rel * Math.max(Math.abs(a), Math.abs(b)) + abs;
// 登録簿との整合（status・params・observables・labels・measures・plots・描画器）
async function registry(id, model, { minPlots = 2, optional = [] } = {}) {
  const s = sims[id];
  ok(!!s && s.status === 'ready', `${id}：登録簿にあり status: ready`);
  if (!s) return null;
  ok(model.id === id, `${id}：モデルの id が登録簿と一致`);
  for (const [k, d] of Object.entries(s.params)) {
    ok(d.label && d.unit != null && d.min <= d.default && d.default <= d.max && d.step > 0, `${id}：パラメータ ${k} にラベル・単位・範囲・刻み・既定値`);
    const n = (d.default - d.min) / d.step; ok(Math.abs(n - Math.round(n)) < 1e-6, `${id}：${k} の既定値が刻みに乗る`);
  }
  ok(s.plots.length >= minPlots, `${id}：グラフが ${minPlots} 個以上`);
  for (const k of Object.keys(s.observables)) ok(!!(s.labels || {})[k], `${id}：observables の ${k} にラベル`);
  const p = toModel(s, merge(s)), tr = buildTrace(model, p);
  for (const sp of s.plots) {
    const o = Array.isArray(sp) ? { x: sp[0], ys: [sp[1]] } : { ...sp, ys: sp.ys || [sp.y] };
    for (const k of [o.x, ...o.ys]) ok(k === 't' || k in s.observables, `${id}：グラフの量 ${k} が observables にある`);
    if (o.mark) ok(Number.isFinite(tr.states[0][o.mark]), `${id}：グラフの目印 ${o.mark} が状態にある`);
  }
  const ms = model.measures(p);
  for (const [k, d] of Object.entries(s.measures || {})) ok((k in ms || optional.includes(k)) && d.label && d.unit != null, `${id}：測定値 ${k} をモデルが出し、ラベルと単位がある`);
  const file = { elm: 'electromagnetism', thermo: 'thermo', atom: 'atomic' }[id.split('.')[0]];
  const mod = await import(`../js/sim/render/${file}.js`), R = Object.values(mod).find(v => v && typeof v === 'object' && v[id])?.[id];
  ok(!!R && typeof R.bounds === 'function' && typeof R.draw === 'function', `${id}：描画器がある`);
  if (!tr.static) { const secs = tr.tEnd / (model.playRate ? model.playRate(p) : 1); ok(secs >= 2 && secs <= 20, `${id}：既定の条件で、1倍の再生が ${secs.toFixed(1)} 秒（2〜20 秒）`); }
  return { s, p, tr };
}
const P = (id, v = {}) => toModel(sims[id], merge(sims[id], v));
import model, { EPS0, cap, state } from '../js/sim/models/electromagnetism/capacitor.js';
const ID = 'elm.capacitor';
await registry(ID, model, { minPlots: 3 });
const cases = [];
for (const proc of [0, 1]) for (const mode of [0, 1]) for (const extra of [{}, { d0: 1, d1: 9, er: 7, V: 60, S: 300 }, { d0: 6, d1: 1.5 }]) cases.push({ proc, mode, ...extra });
for (const v of cases) {
  const p = P(ID, v), tag = JSON.stringify(v), tr = buildTrace(model, p), s0 = tr.states[0], U0 = s0.U;
  ok(near(s0.C * 1e-12, EPS0 * p.S * 1e-4 / (p.d0 * 1e-3), 1e-12), `はじめの電気容量 ε₀S/d₀ ${tag}`);
  ok(tr.states.every(s => near(s.Q, s.C * s.Vc * 1e-3, 1e-12) && near(s.E, s.Vc / (s.d * 1e-3), 1e-12)), `Q = CV、E = V/d ${tag}`);
  ok(tr.states.every(s => (p.mode ? near(s.Vc, p.V, 1e-12) : near(s.Q, s0.Q, 1e-12))), `${p.mode ? 'つないだまま：電圧が一定' : '切りはなす：電気量が一定'} ${tag}`);
  ok(tr.states.every(s => near(s.U, 0.5 * s.Q * s.Vc, 1e-12)), `U = ½QV ${tag}`);
  ok(tr.states.every(s => near(s.U - U0, s.Wext + s.Wb, 1e-9, 1e-12 * Math.abs(U0))), `エネルギーの収支 ΔU = W_外 + W_電池 ${tag}`);
  if (!p.mode) ok(tr.states.every(s => s.Wb === 0), `切りはなすと電池は仕事をしない ${tag}`);
  // 外力の仕事 = ∫F ds（極板・誘電体の動いた距離で数値積分。台形則）
  const L = Math.sqrt(p.S * 1e-4), pos = (s) => (p.proc ? s.x * L : s.d * 1e-3);
  let w = 0; for (let i = 1; i < tr.states.length; i++) { const a = tr.states[i - 1], b = tr.states[i]; w += (a.F + b.F) / 2 * 1e-6 * (pos(b) - pos(a)); }
  const end = tr.states[tr.states.length - 1];
  ok(near(w * 1e9, end.Wext, 1e-4, 1e-9 * Math.abs(U0)), `外力の仕事 ∫F ds = W_外（${(w * 1e9).toPrecision(5)} nJ）${tag}`);
}
// よく知られた結果
{
  const b = (v) => model.measures(P(ID, v)), U0 = state(P(ID), 0).U, Q0 = state(P(ID), 0).Q;
  const a = b({ proc: 0, mode: 0, d0: 2, d1: 4 }), aS = state(P(ID, { proc: 0, mode: 0, d0: 2, d1: 4 }), 1);
  ok(near(a.rC, 0.5, 1e-12) && near(a.V1, 20, 1e-12) && near(a.dU, U0, 1e-12) && near(aS.E, state(P(ID), 0).E, 1e-12), '切りはなして間隔を2倍：C は半分、電圧は2倍、U は2倍、電場は同じ');
  const c = b({ proc: 0, mode: 1, d0: 2, d1: 4 }), cS = state(P(ID, { proc: 0, mode: 1, d0: 2, d1: 4 }), 1);
  ok(near(c.Q1, Q0 / 2, 1e-12) && near(c.dU, -U0 / 2, 1e-12) && near(c.Wb, -U0, 1e-12) && near(c.Wext, U0 / 2, 1e-12) && near(cS.E, state(P(ID), 0).E / 2, 1e-12), 'つないだまま間隔を2倍：Q・U・電場は半分、電池は −CV²/2、外力は +CV²/4 の仕事');
  const d = b({ proc: 1, mode: 1, er: 3 });
  ok(near(d.rC, 3, 1e-12) && near(d.Q1, 3 * Q0, 1e-12) && near(d.Wb, 4 * U0, 1e-12) && near(d.Wext, -2 * U0, 1e-12), 'つないだまま誘電体（ε_r = 3）を入れる：C・Q は3倍、外力の仕事は負（引きこまれる）');
  const e = b({ proc: 1, mode: 0, er: 3 });
  ok(near(e.V1, 10 / 3, 1e-12) && near(e.dU, U0 / 3 - U0, 1e-12) && near(e.Wext, e.dU, 1e-12), '切りはなして誘電体を入れる：電圧と U は 1/ε_r に、外力の仕事 = ΔU < 0');
  // 極限：比誘電率 1 の板・同じ間隔では何も変わらない（注意も出す）
  const f = b({ proc: 1, er: 1 }), g = b({ proc: 0, d0: 3, d1: 3 });
  ok(near(f.rC, 1, 1e-12) && Math.abs(f.dU) < 1e-12 && near(g.rC, 1, 1e-12) && Math.abs(g.Wext) < 1e-12, '比誘電率 1・同じ間隔では、電気容量もエネルギーも変わらない');
  ok(model.validity(P(ID, { proc: 1, er: 1 })).length === 2 && model.validity(P(ID, { d0: 3, d1: 3 })).length === 2, '変化のない条件では、そのことを注意に出す');
  // 途中まで入れた誘電体：差しこんだ部分と空気の部分の並列
  const p = P(ID, { proc: 1, er: 5 });
  ok(near(cap(p, p.d0, 0.4), cap(p, p.d0, 0) * (0.6 + 0.4 * 5), 1e-12), '誘電体を 40% 入れた電気容量は、並列の和 C₀(0.6 + 0.4ε_r)');
}
console.log(`sim_capacitor.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);

// 理想変圧器（elm.transformer）の検査：電圧比・電流比・電力の保存・1次側から見た抵抗・鉄心の磁束
//   node tests/sim_transformer.test.mjs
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
import model, { parts } from '../js/sim/models/electromagnetism/transformer.js';
const ID = 'elm.transformer';
await registry(ID, model);
for (const v of [{}, { n: 4, R: 20, V1: 30 }, { n: 0.1, R: 1000, V1: 200, f: 10 }, { n: 1 }]) {
  const p = P(ID, v), tag = JSON.stringify(v), tr = buildTrace(model, p), Q = parts(p);
  ok(tr.states.every(s => near(s.v2, p.n * s.v1, 1e-12, 1e-12)), `電圧の比 v₂/v₁ = N₂/N₁ ${tag}`);
  ok(tr.states.every(s => near(s.i1, p.n * s.i2, 1e-12, 1e-15) && near(s.i2, s.v2 / p.R, 1e-12, 1e-15)), `電流の比 i₁/i₂ = N₂/N₁、i₂ = v₂/R ${tag}`);
  ok(tr.states.every(s => near(s.p1, s.p2, 1e-12, 1e-12)), `どの瞬間も 1次側の電力 = 2次側の電力 ${tag}`);
  ok(tr.states.every(s => Math.abs(s.i1) < 1e-12 || near(s.v1 / s.i1, p.R / (p.n * p.n), 1e-9)), `1次側から見た抵抗 v₁/i₁ = R(N₁/N₂)² ${tag}`);
  // 実効値：軌跡の二乗平均の平方根（3 周期ちょうど）と測定値
  const rms = (k) => { let s = 0; for (let i = 1; i < tr.t.length; i++) s += (tr.obs[k][i] ** 2 + tr.obs[k][i - 1] ** 2) / 2 * (tr.t[i] - tr.t[i - 1]); return Math.sqrt(s / tr.tEnd); };
  ok(near(rms('v1'), p.V1, 1e-4) && near(rms('v2'), Q.V2, 1e-4) && near(rms('i1'), Q.I1, 1e-4) && near(rms('i2'), Q.I2, 1e-4), `軌跡から求めた実効値が測定値と一致 ${tag}`);
  // 鉄心の磁束：v₁ = N₁ dΦ/dt（数値微分）
  const h = 1e-7 / p.f; let worst = 0;
  for (const t of [0.1, 0.33, 0.71, 1.4].map(x => x / p.f)) worst = Math.max(worst, Math.abs(p.N1 * (model.at(p, t + h).Phi - model.at(p, t - h).Phi) * 1e-3 / (2 * h) - model.at(p, t).v1) / (Math.SQRT2 * p.V1));
  ok(worst < 1e-6, `鉄心の磁束の変化 v₁ = N₁ dΦ/dt（ずれ ${worst.toExponential(1)}）${tag}`);
  const m = model.measures(p);
  ok(near(m.P1, m.P2, 1e-12) && near(m.P1, Q.V2 * Q.V2 / p.R, 1e-12), `平均の電力 V₁I₁ = V₂I₂ = V₂²/R ${tag}`);
}
// 極限・依存：巻き数比 1 なら 1次と2次は同じ。負荷を2倍にすると電流は半分（電圧は変わらない）
{
  const a = model.measures(P(ID, { n: 1 }));
  ok(near(a.V2, P(ID).V1, 1e-12) && near(a.I1, a.I2, 1e-12), '巻き数比 1：電圧も電流も同じ');
  const b = model.measures(P(ID)), c = model.measures(P(ID, { R: 200 }));
  ok(near(c.V2, b.V2, 1e-12) && near(c.I2 / b.I2, 0.5, 1e-12) && near(c.I1 / b.I1, 0.5, 1e-12), '負荷の抵抗を2倍：2次電圧は同じ、電流は1次・2次とも半分');
  ok(model.validity(P(ID)).some(x => x.includes('理想変圧器')), '理想変圧器のモデルであることを注意に書く');
}
console.log(`sim_transformer.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);

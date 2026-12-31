// 断熱変化と等温変化（thermo.adiabatic）の検査：PV^γ・TV^{γ−1}・状態方程式・仕事 = ∫P dV・第1法則・γ の極限
//   node tests/sim_adiabatic.test.mjs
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
import model, { gamma, state, adiabat } from '../js/sim/models/thermo/adiabatic.js';
const ID = 'thermo.adiabatic';
await registry(ID, model);
ok(near(gamma(1.5), 5 / 3, 1e-15) && near(gamma(2.5), 7 / 5, 1e-15), '比熱比：単原子 5/3、2原子 7/5');
for (const v of [{}, { r: 0.25, cv: 2.5 }, { r: 5, cv: 3.5, n: 2, T0: 600, V0: 3 }, { r: 0.6, cv: 3 }]) {
  const p = P(ID, v), tag = JSON.stringify(v), g = gamma(p.cv), tr = buildTrace(model, p), s0 = tr.states[0];
  const PV = (s) => s.Pa * 1e5 * (s.V * 1e-3) ** g, TV = (s) => s.Ta * (s.V * 1e-3) ** (g - 1);
  ok(tr.states.every(s => near(PV(s), PV(s0), 1e-12) && near(TV(s), TV(s0), 1e-12)), `断熱：PV^γ・TV^{γ−1} が一定 ${tag}`);
  ok(tr.states.every(s => near(s.Pa * 1e5 * s.V * 1e-3, p.n * p.R * s.Ta, 1e-12) && near(s.Pi * 1e5 * s.V * 1e-3, p.n * p.R * p.T0, 1e-12)), `どちらも状態方程式 PV = nRT ${tag}`);
  ok(tr.states.every(s => near(s.dUa, -s.Wa, 1e-12, 1e-12) && s.Qa === 0 && near(s.dUa, p.n * p.cv * p.R * (s.Ta - p.T0), 1e-9, 1e-12)), `断熱：Q = 0、ΔU = nC_VΔT = −W ${tag}`);
  ok(tr.states.every(s => s.dUi === 0 && near(s.Qi, s.Wi, 1e-15, 1e-15)), `等温：ΔU = 0、Q = W ${tag}`);
  // 仕事 = p–V 図の面積（台形則。気体が外部にした仕事）
  let wa = 0, wi = 0;
  for (let i = 1; i < tr.states.length; i++) { const a = tr.states[i - 1], b = tr.states[i], dV = (b.V - a.V) * 1e-3; wa += (a.Pa + b.Pa) / 2 * 1e5 * dV; wi += (a.Pi + b.Pi) / 2 * 1e5 * dV; }
  const e = tr.states[tr.states.length - 1];
  ok(near(wa, e.Wa, 1e-4) && near(wi, e.Wi, 1e-4), `仕事 W = ∫P dV（断熱 ${wa.toPrecision(5)} J・等温 ${wi.toPrecision(5)} J）${tag}`);
  // 膨張：断熱は温度が下がり、圧力は等温より低い。圧縮：逆
  const exp = p.r > 1;
  ok(exp ? (e.Ta < p.T0 && e.Pa < e.Pi && e.Wa > 0 && e.Wa < e.Wi) : (e.Ta > p.T0 && e.Pa > e.Pi && e.Wa < 0 && e.Wa < e.Wi), `${exp ? '膨張：断熱は温度が下がり、等温より圧力が低く、仕事が少ない' : '圧縮：断熱は温度が上がり、等温より圧力が高く、多くの仕事を要する'} ${tag}`);
  ok(near(adiabat(p, p.cv, e.V), e.Pa, 1e-12), `描画の断熱線（adiabat）がモデルの状態と一致 ${tag}`);
}
// 極限：C_V が大きい（γ → 1）ほど、断熱線は等温線に近づく
{
  const d = (cv) => { const e = state(P(ID, { cv, r: 3 }), 1); return Math.abs(e.Pa - e.Pi) / e.Pi; };
  ok(d(1.5) > d(2.5) && d(2.5) > d(3.5), 'C_V/R を大きくする（γ を 1 に近づける）と、断熱線は等温線に近づく');
  const tiny = { ...P(ID), cv: 1e6 }, e = state(tiny, 1);
  ok(near(e.Pa, e.Pi, 1e-5) && near(e.Wa, e.Wi, 1e-5), 'γ → 1 の極限で断熱変化は等温変化と同じ');
  ok(model.validity(P(ID, { r: 1 })).length === 2, '体積が変わらない条件では注意を出す');
}
console.log(`sim_adiabatic.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);

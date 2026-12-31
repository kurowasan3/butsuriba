// ホイートストンブリッジ（elm.wheatstone）の検査：キルヒホッフの法則・テブナンの定理との一致・つり合いの条件
//   node tests/sim_wheatstone.test.mjs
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
import model, { solve, balance, DUR } from '../js/sim/models/electromagnetism/wheatstone.js';
const ID = 'elm.wheatstone';
await registry(ID, model);
for (const v of [{}, { r: 4, RG: 5, R1: 300, R2: 50, Rx: 20, Rmax: 600 }, { E: 12, R1: 10, R2: 1000, Rx: 1000, Rmax: 2000, RG: 500 }]) {
  const p = P(ID, v), tag = JSON.stringify(v);
  for (const R3 of [0, 1e-3, 7, p.Rmax / 3, balance(p), p.Rmax]) {
    const c = solve(p, R3), I = c.I;
    const kcl = near(c.I1, c.I2 + c.IG, 1e-9, 1e-15) && near(c.I3 + c.IG, c.Ix, 1e-9, 1e-15) && near(c.I, c.I2 + c.Ix, 1e-9, 1e-15);
    const kvl = near(c.VA, p.E - p.r * I, 1e-9, 1e-15) && near(c.VA - c.VC, c.I1 * p.R1, 1e-9, 1e-15) && near(c.VC - c.VD, c.IG * p.RG, 1e-9, 1e-15) && (R3 === 0 || near(c.VA - c.VD, c.I3 * R3, 1e-9, 1e-15));
    ok(kcl && kvl, `キルヒホッフの法則（節点の電流・各抵抗の電圧）R₃ = ${+R3.toPrecision(4)} Ω ${tag}`);
    if (p.r === 0) {
      // テブナンの定理：C・D から見た開放電圧と内部抵抗（電池の内部抵抗 0 のとき）
      const Vth = p.E * (p.R2 / (p.R1 + p.R2) - p.Rx / (R3 + p.Rx)), Rth = p.R1 * p.R2 / (p.R1 + p.R2) + R3 * p.Rx / (R3 + p.Rx);
      ok(near(c.IG, Vth / (Rth + p.RG), 1e-9, 1e-15), `検流計の電流がテブナンの定理の値と一致 R₃ = ${+R3.toPrecision(4)} Ω ${tag}`);
    }
  }
  const Rb = balance(p), cb = solve(p, Rb), scale = Math.abs(solve(p, 0).IG) + Math.abs(solve(p, p.Rmax).IG);
  ok(Math.abs(cb.IG) < 1e-12 * scale && near(cb.VC, cb.VD, 1e-12), `R₃ = R₁R_x/R₂ で検流計の電流が 0（C と D が同じ電位）${tag}`);
  ok(Math.abs(solve(p, Rb * 1.01).IG) > 1e-6 * scale && Math.sign(solve(p, Rb * 0.9).IG) !== Math.sign(solve(p, Rb * 1.1).IG), `つり合いの前後で検流計の電流の向きが逆になる ${tag}`);
  // 軌跡から、電流の向きが変わる R₃ を読みとると、つり合いの条件の値
  const tr = buildTrace(model, p); let cross = null;
  for (let i = 1; i < tr.t.length; i++) if (tr.obs.IG[i - 1] * tr.obs.IG[i] <= 0 && tr.obs.IG[i - 1] !== tr.obs.IG[i]) { const a = tr.obs.IG[i - 1], b = tr.obs.IG[i]; cross = tr.obs.R3[i - 1] + (tr.obs.R3[i] - tr.obs.R3[i - 1]) * a / (a - b); break; }
  if (Rb <= p.Rmax) ok(cross != null && near(cross, Rb, 1e-3), `軌跡で I_G が 0 になる R₃ = ${cross?.toPrecision(5)} Ω（R₁R_x/R₂ = ${Rb.toPrecision(5)} Ω）${tag}`);
  const m = model.measures(p);
  ok(near(m.Rx, p.Rx, 1e-12) && (Rb > p.Rmax ? m.tbal === null : near(m.tbal, DUR * Rb / p.Rmax, 1e-12)), `測定値：つり合いから R_x を求め直せる・つり合う時刻 ${tag}`);
}
// つり合いは電池・検流計によらない
{
  const a = P(ID), b = P(ID, { E: 9, RG: 400, r: 6 });
  ok(Math.abs(solve(a, balance(a)).IG) < 1e-15 && Math.abs(solve(b, balance(b)).IG) < 1e-15 && near(balance(a), balance(b), 1e-15), 'つり合う R₃ は電池の起電力・内部抵抗・検流計の抵抗によらない');
  ok(model.validity(P(ID, { R1: 1000, R2: 10, Rmax: 200 })).length === 1 && model.validity(P(ID)).length === 0, 'つり合う R₃ が可変抵抗の範囲の外なら注意を出す');
}
console.log(`sim_wheatstone.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);

// 空気の抵抗を受ける落下 mech.drag：解析解と運動方程式・終端速度 mg/k・時定数 m/k・抵抗が小さい極限は自由落下・エネルギーの収支・登録簿と描画器
//   node tests/sim_drag.test.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildTrace, stateAt } from '../js/sim/core/trace.js';
import { merge, toModel } from '../js/sim/core/params.js';
import { RENDERERS } from '../js/sim/render/index.js';
import { viewport } from '../js/sim/render/draw.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const near = (a, b, rel = 1e-9) => Math.abs(a - b) <= rel * Math.max(1, Math.abs(b));
const sims = JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations;
// 登録簿との整合：ready・モデルの id・既定値が範囲内・グラフ2つ以上（データが有限）・measures の名前と単位・描画器が全パラメータの端の値で例外なく描ける
async function checkRegistry(id) {
  const sim = sims.find(s => s.id === id);
  ok(sim && sim.status === 'ready', `${id}：登録簿にあり status = ready`);
  const model = (await import(`../js/sim/models/${sim.model}.js`)).default;
  ok(model.id === id, `${id}：モデルの id が一致`);
  ok(sim.plots.length >= 2, `${id}：グラフが2つ以上`);
  for (const [k, d] of Object.entries(sim.params)) ok(d.label && d.unit != null && d.min <= d.default && d.default <= d.max && d.step > 0, `${id}：パラメータ ${k} にラベル・単位・範囲・刻み・既定値`);
  ok(Object.values(sim.measures || {}).every(m => m.label && m.unit), `${id}：measures にラベルと単位`);
  const pm = toModel(sim, merge(sim)), ms = model.measures(pm);
  ok(Object.keys(sim.measures).every(k => k in ms), `${id}：measures の量をモデルが返す`);
  const R = RENDERERS[id];
  ok(R && typeof R.bounds === 'function' && typeof R.draw === 'function', `${id}：描画器がある`);
  // 偽のキャンバス（呼び出しを受けるだけ）で、既定値と各パラメータの最小・最大で描く
  const calls = { n: 0, bad: 0 };
  const ctx = new Proxy({}, { get(t, k) {
    if (k === 'measureText') return (s) => ({ width: String(s).length * 7 });
    if (k === 'createImageData') return (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) });
    if (k in t) return t[k];
    return (...a) => { calls.n++; if (a.some(x => typeof x === 'number' && !Number.isFinite(x))) calls.bad++; };
  }, set(t, k, v) { t[k] = v; return true; } });
  globalThis.document = { documentElement: {}, createElement: () => ({ getContext: () => ctx }) };
  const C = { ink: '#000', ink2: '#333', ink3: '#666', line: '#ccc', card: '#fff', paper: '#eee', accent: '#00f', force: '#f00', vel: '#00f', comp: '#808', cur: '#a60', good: '#080' };
  const presets = [{}];
  for (const [k, d] of Object.entries(sim.params)) presets.push({ [k]: d.min }, { [k]: d.max });
  let thrown = null;
  for (const pr of presets) {
    const p = toModel(sim, merge(sim, pr));
    if (model.validity) ok(Array.isArray(model.validity(p)), `${id}：validity は配列`);
    let tr; try { tr = buildTrace(model, p); } catch (e) { thrown = `${JSON.stringify(pr)}：軌跡 ${e.message}`; continue; }
    for (const sp of sim.plots) {
      const o = Array.isArray(sp) ? { x: sp[0], ys: [sp[1]] } : { ...sp, ys: sp.ys || [sp.y] };
      for (const tt of [0, tr.tEnd / 2, tr.tEnd]) {
        const src = o.snap ? model.snapshot(p, tt) : tr.obs, xs = o.x === 't' && !o.snap ? tr.t : src[o.x];
        if (!(xs && o.ys.every(y => src[y] && src[y].length === xs.length && src[y].every(Number.isFinite)))) { if (!(id === 'wave.doppler2d' && !model.applicable(p).ok)) thrown = `${JSON.stringify(pr)}：グラフ ${o.ys}-${o.x} のデータ`; }
        if (!o.snap) break;
      }
    }
    try {
      const b = R.bounds(p, tr);
      ok([b.xmin, b.xmax, b.ymin, b.ymax].every(Number.isFinite) && b.xmax > b.xmin && b.ymax > b.ymin, `${id}：表示範囲が有限 ${JSON.stringify(pr)}`);
      for (const [W, H] of [[358, 280], [700, 360]]) { const V = { ...viewport(W, H, b), b, W, H }; for (const tt of [0, tr.tEnd * 0.37, tr.tEnd]) R.draw(ctx, V, stateAt(tr, tt), p, tr, C, model, tt); }
    } catch (e) { thrown = `${JSON.stringify(pr)}：描画 ${e.stack}`; }
  }
  ok(!thrown, `${id}：パラメータの端の値でも軌跡・グラフ・描画ができる ${thrown || ''}`);
  ok(calls.n > 50 && calls.bad === 0, `${id}：描画で NaN・無限大の座標を使わない（${calls.bad}/${calls.n}）`);
  return { sim, model };
}
const { model: m } = await checkRegistry('mech.drag');
const { G } = await import('../js/sim/models/mechanics/drag.js');
for (const p of [{ m: 1, k: 0.5, v0: 0 }, { m: 2, k: 3, v0: 25 }, { m: 0.3, k: 0.1, v0: -15 }]) {
  const vt = p.m * G / p.k, tau = p.m / p.k;
  ok(near(m.vt(p), vt, 1e-12) && near(m.tau(p), tau, 1e-12), `終端速度 mg/k・時定数 m/k ${JSON.stringify(p)}`);
  const h = 1e-5;
  let worst = 0;
  for (const t of [0.1, tau, 3 * tau]) {
    const a = (m.at(p, t + h).v - m.at(p, t - h).v) / (2 * h), s = m.at(p, t), dy = (m.at(p, t + h).y - m.at(p, t - h).y) / (2 * h);
    worst = Math.max(worst, Math.abs(p.m * a - (p.m * G - p.k * s.v)) / (p.m * G), Math.abs(dy - s.v) / vt, Math.abs(s.a - a) / G);
  }
  ok(worst < 1e-6, `運動方程式 m dv/dt = mg − kv・dy/dt = v を満たす（ずれ ${worst.toExponential(1)}）`);
  ok(near(m.at(p, tau).v - vt, (p.v0 - vt) / Math.E, 1e-12), 't = τ で終端速度との差は 1/e');
  ok(Math.abs(m.at(p, 40 * tau).v - vt) < 1e-12 * vt + 1e-9, '十分に時間がたつと終端速度');
  // エネルギーの収支：mgy = ΔK + Q、Q = ∫ kv² dt（数値積分で照合）
  let Q = 0; const n = 20000, T = 3 * tau; for (let i = 0; i < n; i++) { const v = m.at(p, T * (i + 0.5) / n).v; Q += p.k * v * v * T / n; }
  const s = m.at(p, T);
  ok(near(s.Q, Q, 1e-6) && near(s.Wg, s.K - 0.5 * p.m * p.v0 ** 2 + s.Q, 1e-12), '抵抗で失ったエネルギー Q = ∫kv² dt、mgy = ΔK + Q');
  const tr = buildTrace(m, p);
  ok(tr.obs.v.every((v, i) => i === 0 || Math.abs(v - vt) <= Math.abs(tr.obs.v[i - 1] - vt) + 1e-12), '速度は終端速度に単調に近づく（追い越さない）');
}
// 極限：抵抗が小さい（k → 0）ときは自由落下 v = v0 + gt、y = v0 t + ½gt²
{
  const p = { m: 1, k: 1e-7, v0: 3 };
  ok(near(m.at(p, 2).v, 3 + G * 2, 1e-6) && near(m.at(p, 2).y, 6 + 0.5 * G * 4, 1e-6), 'k → 0 で自由落下');
}
// 質量を2倍 → 終端速度も時定数も2倍
ok(near(m.vt({ m: 2, k: 0.5 }) / m.vt({ m: 1, k: 0.5 }), 2, 1e-12) && near(m.tau({ m: 2, k: 0.5 }) / m.tau({ m: 1, k: 0.5 }), 2, 1e-12), '質量を2倍にすると終端速度も時定数も2倍');
ok(near(m.measures({ m: 1, k: 0.5, v0: 0 }).t95, 2 * Math.log(20), 1e-12), '差が 5% になる時刻 τ ln20');
ok(m.validity({ m: 5, k: 0.1, v0: 0 }).length >= 1 && m.validity({ m: 1, k: 0.5, v0: 0 }).length === 0, '終端速度が大きすぎるとモデルの注意');

console.log(`sim_drag.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;

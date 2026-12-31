// wave.doppler2d を ready にしたことの検査：登録簿（params の名前と既定値は図の提案のまま）・一覧とプレーヤーで遊べる（描画器・グラフ2つ以上）・グラフの値がモデルと一致
//   node tests/sim_doppler2d_ready.test.mjs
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
const { sim, model: m } = await checkRegistry('wave.doppler2d');
// 解説の図（WAV-DOP-214 の提案）が使う params の名前と既定値は変えない
const keep = { f0: 680, V: 340, vs: 20, D: 34, vox: 0, voy: 0 };
ok(JSON.stringify(Object.keys(sim.params)) === JSON.stringify(Object.keys(keep)) && Object.entries(keep).every(([k, v]) => sim.params[k].default === v), 'params の名前と既定値は figure のときのまま');
const p = toModel(sim, merge(sim)), tr = buildTrace(m, p);
// 最接近のころ、振動数は f₀ をまたいで高 → 低に変わる（観測者が静止）
ok(tr.obs.f[0] > p.f0 && tr.obs.f[tr.obs.f.length - 1] < p.f0, '近づくときは高く、遠ざかるときは低く聞こえる');
ok(tr.obs.f.every((f, i) => i === 0 || f <= tr.obs.f[i - 1] + 1e-9), '振動数は時間とともに単調に下がる（観測者が静止）');
ok(tr.states.every(s => near(s.f, p.f0 * p.V / (p.V - s.vr), 1e-9)), 'グラフの振動数 = f₀V/(V − 視線方向の成分)');
const i0 = tr.obs.f.findIndex(f => f < p.f0);
ok(Math.abs(tr.obs.tr[i0] - p.D / p.V) < 2 * (tr.t[1] - tr.t[0]), '振動数が f₀ になるのは、最接近点で出した音が届く時刻 D/V');
ok(sim.plots.length >= 2 && sim.plots.every(sp => (Array.isArray(sp) ? sp[0] : sp.x) === 'tr'), '横軸はどれも「聞いた時刻」');
ok(m.validity({ ...p, vs: 360 }).length === 2, '音速以上ではモデルの範囲外と注意');

console.log(`sim_doppler2d_ready.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
